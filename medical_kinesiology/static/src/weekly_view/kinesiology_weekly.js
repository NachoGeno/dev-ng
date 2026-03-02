/** @odoo-module **/

import { Component, onWillStart, onMounted, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { rpc } from "@web/core/network/rpc";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";

const STATE_COLORS = {
    reserved: "#3B82F6",
    done: "#10B981",
    absent: "#EF4444",
    canceled: "#9CA3AF",
};

const STATE_LABELS = {
    reserved: "Agendado",
    done: "Completada",
    absent: "Ausente",
    canceled: "Cancelado",
};

const DAY_NAMES = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"];

export class KinesiologyWeekly extends Component {
    static template = "medical_kinesiology.WeeklyView";
    static props = { ...standardActionServiceProps };

    setup() {
        this.notification = useService("notification");
        this.actionService = useService("action");

        this.state = useState({
            therapists: [],
            selectedTherapistId: null,
            weekStart: this._getMonday(new Date()),
            days: [],
            timeSlots: [],
            grid: {},
            slotDuration: 30,
            concurrentCapacity: 1,
            agendaDays: [],
            loading: false,
            // Modal slot detail
            showSlotModal: false,
            slotModalDate: "",
            slotModalTime: 0,
            slotModalTimeLabel: "",
            slotModalAppointments: [],
            // Modal create appointment
            showCreateModal: false,
            createDate: "",
            createTime: 0,
            createTimeLabel: "",
            patientSearch: "",
            patients: [],
            selectedPatientId: null,
            selectedPatientName: "",
            patientOrders: [],
            selectedOrderId: null,
            // Create order inline
            showCreateOrder: false,
            services: [],
            selectedServiceId: null,
            orderSessions: 10,
            orderDiagnosis: "",
            prestadoraSearch: "",
            prestadoras: [],
            selectedPrestadoraId: null,
            selectedPrestadoraName: "",
            creatingOrder: false,
            // Recurring
            showRecurring: false,
            recurringSessions: 10,
            recurringDays: [false, false, false, false, false, false, false],
            recurringPreview: [],
            recurringLoading: false,
        });

        onMounted(() => {
            this._injectModalStyles();
        });

        onWillStart(async () => {
            await this._loadTherapists();
        });
    }

    _injectModalStyles() {
        const existing = document.getElementById("kw-modal-styles");
        if (existing) existing.remove();
        const bodyStyle = window.getComputedStyle(document.body);
        const bg = bodyStyle.backgroundColor || "#1e1e1e";
        const fg = bodyStyle.color || "#e0e0e0";
        const dark = this._isDarkTheme();
        const brd = dark ? "rgba(255,255,255,0.08)" : "rgba(0,0,0,0.1)";
        const brd2 = dark ? "rgba(255,255,255,0.12)" : "rgba(0,0,0,0.15)";
        const subtle = dark ? "rgba(255,255,255,0.04)" : "rgba(0,0,0,0.02)";
        const subtle2 = dark ? "rgba(255,255,255,0.08)" : "rgba(0,0,0,0.04)";
        const muted = dark ? "rgba(255,255,255,0.45)" : "rgba(0,0,0,0.45)";
        const accent = "#714B67";
        const accentBg = dark ? "rgba(113,75,103,0.25)" : "rgba(113,75,103,0.08)";
        const style = document.createElement("style");
        style.id = "kw-modal-styles";
        style.textContent = `
            /* ── Modal Box ── */
            .kw-modal-box {
                background: ${bg} !important; color: ${fg} !important;
                border: 1px solid ${brd2}; border-radius: 12px;
                box-shadow: 0 24px 80px rgba(0,0,0,0.4), 0 0 0 1px ${brd};
                overflow: hidden;
            }
            .kw-modal-sm { width: 440px; max-width: 92vw; max-height: 85vh; display: flex; flex-direction: column; }
            .kw-modal-lg { width: 560px; max-width: 92vw; max-height: 88vh; display: flex; flex-direction: column; }

            /* ── Modal Head ── */
            .kw-modal-head {
                display: flex; align-items: center; gap: 12px;
                padding: 16px 20px; border-bottom: 1px solid ${brd};
            }
            .kw-modal-icon {
                width: 36px; height: 36px; border-radius: 8px;
                background: ${subtle2}; display: flex; align-items: center; justify-content: center;
                font-size: 1rem; flex-shrink: 0;
            }
            .kw-icon-primary { background: ${accentBg} !important; color: ${accent} !important; }
            .kw-modal-title { flex: 1; }
            .kw-modal-title h5 { margin: 0; font-size: 1rem; font-weight: 600; }
            .kw-modal-subtitle { font-size: 0.78rem; opacity: 0.55; }
            .kw-modal-close {
                width: 32px; height: 32px; border-radius: 8px; border: none;
                background: transparent; color: ${fg}; opacity: 0.5;
                display: flex; align-items: center; justify-content: center; cursor: pointer;
                transition: all 0.15s;
            }
            .kw-modal-close:hover { background: ${subtle2}; opacity: 1; }

            /* ── Modal Content ── */
            .kw-modal-content { padding: 16px 20px; overflow-y: auto; flex: 1; }

            /* ── Modal Actions / Foot ── */
            .kw-modal-actions { padding: 12px 20px; border-top: 1px solid ${brd}; }
            .kw-modal-foot {
                padding: 12px 20px; border-top: 1px solid ${brd};
                display: flex; justify-content: flex-end; gap: 8px;
            }

            /* ── Appointment Card ── */
            .kw-apt-card {
                display: flex; align-items: flex-start; gap: 12px;
                padding: 12px; border-radius: 8px; margin-bottom: 8px;
                background: ${subtle}; border: 1px solid ${brd};
                transition: background 0.15s;
            }
            .kw-apt-card:hover { background: ${subtle2}; }
            .kw-apt-indicator { width: 4px; border-radius: 2px; min-height: 40px; flex-shrink: 0; }
            .kw-apt-info { flex: 1; min-width: 0; }
            .kw-apt-name { font-weight: 600; font-size: 0.9rem; }
            .kw-apt-detail { font-size: 0.78rem; opacity: 0.55; }
            .kw-apt-diagnosis { font-size: 0.78rem; margin-top: 4px; }
            .kw-apt-label { font-size: 0.65rem; font-weight: 700; text-transform: uppercase; opacity: 0.5; margin-right: 4px; }
            .kw-apt-badge {
                font-size: 0.7rem; padding: 2px 8px; border-radius: 10px;
                color: white; font-weight: 500; white-space: nowrap; flex-shrink: 0;
            }

            /* ── Appointment Actions ── */
            .kw-apt-actions {
                display: flex; gap: 6px; margin-top: 8px; flex-wrap: wrap; align-items: center;
            }
            .kw-state-btn {
                padding: 4px 10px; border-radius: 6px; border: none;
                font-size: 0.72rem; font-weight: 600; cursor: pointer;
                transition: all 0.15s; opacity: 0.85;
            }
            .kw-state-btn:hover { opacity: 1; }
            .kw-state-done {
                background: rgba(16,185,129,0.15); color: #10B981;
            }
            .kw-state-done:hover { background: rgba(16,185,129,0.25); }
            .kw-state-absent {
                background: rgba(245,158,11,0.15); color: #F59E0B;
            }
            .kw-state-absent:hover { background: rgba(245,158,11,0.25); }
            .kw-state-cancel {
                background: rgba(239,68,68,0.15); color: #EF4444;
            }
            .kw-state-cancel:hover { background: rgba(239,68,68,0.25); }
            .kw-state-undo {
                background: ${subtle2}; color: ${fg}; opacity: 0.6;
            }
            .kw-state-undo:hover { opacity: 1; }
            .kw-state-done-label { font-size: 0.75rem; color: #10B981; font-weight: 500; }
            .kw-state-absent-label { font-size: 0.75rem; color: #F59E0B; font-weight: 500; }
            .kw-state-cancel-label { font-size: 0.75rem; color: #EF4444; font-weight: 500; }
            .kw-state-plus {
                background: rgba(234,179,8,0.15); color: #EAB308;
            }
            .kw-state-plus:hover { background: rgba(234,179,8,0.3); }
            .kw-state-plus-paid {
                background: rgba(16,185,129,0.2); color: #10B981;
            }
            .kw-state-plus-paid:hover { background: rgba(16,185,129,0.35); }

            /* ── Patient Card ── */
            .kw-patient-card {
                background: ${subtle}; border: 1px solid ${brd}; border-radius: 10px;
                padding: 10px 14px; margin-bottom: 12px;
                display: grid; grid-template-columns: 1fr 1fr; gap: 6px 16px;
            }
            .kw-patient-card-row {
                display: flex; justify-content: space-between; align-items: center;
                font-size: 0.8rem; padding: 2px 0;
            }
            .kw-patient-card-label {
                font-weight: 600; opacity: 0.55; text-transform: uppercase; font-size: 0.68rem;
            }
            .kw-patient-card-value { font-weight: 500; }

            /* ── Empty State ── */
            .kw-empty-state {
                display: flex; flex-direction: column; align-items: center; gap: 8px;
                padding: 32px 0; opacity: 0.4; font-size: 0.9rem;
            }
            .kw-empty-state i { font-size: 2rem; }

            /* ── Buttons ── */
            .kw-btn-add {
                width: 100%; padding: 10px; border-radius: 8px; border: 2px dashed ${brd2};
                background: transparent; color: ${accent}; font-weight: 600; font-size: 0.9rem;
                cursor: pointer; transition: all 0.15s;
            }
            .kw-btn-add:hover { background: ${accentBg}; border-color: ${accent}; }
            .kw-slot-full { text-align: center; opacity: 0.4; font-size: 0.85rem; padding: 8px 0; }
            .kw-btn-cancel {
                padding: 8px 20px; border-radius: 8px; border: 1px solid ${brd2};
                background: transparent; color: ${fg}; font-size: 0.85rem; cursor: pointer;
                transition: all 0.15s;
            }
            .kw-btn-cancel:hover { background: ${subtle2}; }
            .kw-btn-confirm {
                padding: 8px 24px; border-radius: 8px; border: none;
                background: ${accent}; color: white; font-weight: 600; font-size: 0.85rem;
                cursor: pointer; transition: all 0.15s;
            }
            .kw-btn-confirm:hover { opacity: 0.9; }
            .kw-btn-confirm:disabled { opacity: 0.35; cursor: not-allowed; }

            /* ── Fields ── */
            .kw-field { margin-bottom: 16px; }
            .kw-field-label { display: block; font-size: 0.78rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; opacity: 0.55; margin-bottom: 6px; }
            .kw-required { color: #e74c3c; font-size: 0.7rem; text-transform: lowercase; font-weight: 400; margin-left: 4px; }
            .kw-input {
                background: ${subtle2} !important; color: ${fg} !important;
                border: 1px solid ${brd2} !important; border-radius: 8px !important;
                padding: 10px 12px !important; font-size: 0.9rem !important;
            }
            .kw-input::placeholder { color: ${muted} !important; }
            .kw-input:focus { border-color: ${accent} !important; box-shadow: 0 0 0 2px ${accentBg} !important; }
            .kw-select {
                width: 250px; background: ${subtle2} !important; color: ${fg} !important;
                border: 1px solid ${brd} !important; border-radius: 8px !important;
            }

            /* ── Autocomplete ── */
            .kw-autocomplete {
                position: absolute; top: 100%; left: 0; right: 0; z-index: 1100;
                background: ${bg} !important; border: 1px solid ${brd2};
                border-radius: 8px; margin-top: 4px; max-height: 200px; overflow-y: auto;
                box-shadow: 0 8px 24px rgba(0,0,0,0.3);
            }
            .kw-autocomplete-item {
                padding: 10px 14px; cursor: pointer; font-size: 0.88rem;
                transition: background 0.1s;
            }
            .kw-autocomplete-item:hover { background: ${subtle2}; }

            /* ── Order Card ── */
            .kw-order-card {
                display: flex; gap: 12px; padding: 12px; border-radius: 8px;
                border: 2px solid ${brd}; margin-bottom: 8px; cursor: pointer;
                transition: all 0.15s;
            }
            .kw-order-card:hover { border-color: ${accent}; }
            .kw-order-card.kw-order-selected { border-color: ${accent}; background: ${accentBg}; }
            .kw-order-radio { display: flex; align-items: flex-start; padding-top: 2px; }
            .kw-radio-off {
                width: 18px; height: 18px; border-radius: 50%; border: 2px solid ${brd2};
            }
            .kw-radio-on {
                width: 18px; height: 18px; border-radius: 50%; border: 2px solid ${accent};
                background: ${accent}; box-shadow: inset 0 0 0 3px ${bg};
            }
            .kw-order-info { flex: 1; min-width: 0; }
            .kw-order-name { font-weight: 600; font-size: 0.88rem; }
            .kw-order-sessions {
                font-size: 0.72rem; padding: 2px 8px; border-radius: 10px;
                background: ${subtle2}; font-weight: 500;
            }
            .kw-order-meta { font-size: 0.78rem; opacity: 0.55; margin-top: 2px; }
            .kw-order-dx { font-size: 0.78rem; opacity: 0.7; margin-top: 2px; }
            .kw-empty-orders { font-size: 0.85rem; opacity: 0.5; padding: 12px; font-style: italic; }

            /* ── Info Row ── */
            .kw-info-row {
                display: flex; gap: 1px; border-radius: 8px; overflow: hidden;
                margin-bottom: 16px; background: ${brd};
            }
            .kw-info-item {
                flex: 1; padding: 10px 14px; background: ${subtle};
                display: flex; flex-direction: column; gap: 2px;
            }
            .kw-info-label { font-size: 0.7rem; text-transform: uppercase; opacity: 0.45; font-weight: 600; }
            .kw-info-value { font-size: 0.88rem; font-weight: 500; }

            /* ── Recurring Section ── */
            .kw-recurring-section {
                display: flex; justify-content: space-between; align-items: center;
                padding: 14px 16px; border-radius: 8px; border: 1px solid ${brd};
                cursor: pointer; margin-bottom: 12px; transition: border-color 0.15s;
            }
            .kw-recurring-section:hover { border-color: ${accent}; }
            .kw-recurring-left { display: flex; align-items: center; gap: 12px; }
            .kw-recurring-icon { font-size: 1.1rem; opacity: 0.4; }
            .kw-switch {
                width: 42px; height: 24px; border-radius: 12px; position: relative;
                background: ${brd2}; transition: background 0.2s; flex-shrink: 0;
            }
            .kw-switch-on { background: ${accent} !important; }
            .kw-switch-thumb {
                width: 18px; height: 18px; border-radius: 50%; background: white;
                position: absolute; top: 3px; left: 3px; transition: transform 0.2s;
                box-shadow: 0 1px 3px rgba(0,0,0,0.3);
            }
            .kw-switch-on .kw-switch-thumb { transform: translateX(18px); }

            /* ── Recurring Panel ── */
            .kw-recurring-panel {
                padding: 16px; border-radius: 8px; border: 1px solid ${brd};
                background: ${subtle}; margin-bottom: 12px;
            }

            /* ── Day Pills ── */
            .kw-day-pills { display: flex; gap: 6px; }
            .kw-day-pill {
                width: 36px; height: 36px; border-radius: 50%; display: flex;
                align-items: center; justify-content: center; font-size: 0.8rem;
                font-weight: 600; cursor: pointer; border: 2px solid ${brd2};
                transition: all 0.15s; user-select: none;
            }
            .kw-day-pill:hover { border-color: ${accent}; }
            .kw-day-active { background: ${accent} !important; border-color: ${accent} !important; color: white !important; }

            /* ── Preview ── */
            .kw-preview {
                max-height: 180px; overflow-y: auto; border-radius: 8px;
                border: 1px solid ${brd};
            }
            .kw-preview-row {
                display: flex; justify-content: space-between; align-items: center;
                padding: 8px 14px; border-bottom: 1px solid ${brd};
                font-size: 0.82rem;
            }
            .kw-preview-row:last-child { border-bottom: none; }
            .kw-preview-num { font-weight: 600; }
            .kw-preview-date { opacity: 0.55; }

            /* ── New Order Form ── */
            .kw-btn-new-order {
                padding: 4px 12px; border-radius: 6px; border: 1px solid ${accent};
                background: transparent; color: ${accent}; font-size: 0.75rem;
                font-weight: 600; cursor: pointer; transition: all 0.15s;
            }
            .kw-btn-new-order:hover { background: ${accentBg}; }
            .kw-new-order-form {
                padding: 16px; border-radius: 8px; border: 2px solid ${accent};
                background: ${accentBg}; margin-bottom: 8px;
            }
            .kw-new-order-title {
                font-weight: 600; font-size: 0.88rem; margin-bottom: 14px;
                color: ${accent};
            }
            .kw-btn-confirm-order {
                width: 100%; padding: 10px; border-radius: 8px; border: none;
                background: ${accent}; color: white; font-weight: 600; font-size: 0.85rem;
                cursor: pointer; transition: all 0.15s; margin-top: 4px;
            }
            .kw-btn-confirm-order:hover { opacity: 0.9; }
            .kw-btn-confirm-order:disabled { opacity: 0.35; cursor: not-allowed; }

            /* ── Top Bar ── */
            .kw-badge-info {
                font-size: 0.75rem; padding: 4px 10px; border-radius: 6px;
                background: ${subtle2}; opacity: 0.6;
            }
            .kw-nav-btn {
                padding: 6px 10px; border-radius: 6px; border: 1px solid ${brd} !important;
                background: transparent !important; color: ${fg} !important;
            }
            .kw-nav-btn:hover { background: ${subtle2} !important; }
            .kw-nav-today { font-weight: 600; }
            .kw-week-label { font-weight: 600; font-size: 0.9rem; padding: 0 12px; }
        `;
        document.head.appendChild(style);
    }

    _isDarkTheme() {
        const bg = window.getComputedStyle(document.body).backgroundColor;
        const match = bg.match(/\d+/g);
        if (match) {
            const [r, g, b] = match.map(Number);
            return (r + g + b) / 3 < 128;
        }
        return false;
    }

    // ─── Data Loading ─────────────────────────────────────────────

    async _loadTherapists() {
        const result = await rpc("/kinesiology/weekly/therapists", {});
        this.state.therapists = result;
        if (result.length > 0) {
            this.state.selectedTherapistId = result[0].id;
            await this._loadWeekData();
        }
    }

    async _loadWeekData() {
        if (!this.state.selectedTherapistId) return;
        this.state.loading = true;
        try {
            const result = await rpc("/kinesiology/weekly/data", {
                therapist_id: this.state.selectedTherapistId,
                week_start: this._formatDate(this.state.weekStart),
            });
            this.state.days = result.days;
            this.state.timeSlots = result.time_slots;
            this.state.grid = result.grid;
            this.state.slotDuration = result.slot_duration;
            this.state.concurrentCapacity = result.concurrent_capacity;
            this.state.agendaDays = result.agenda_days || [];
        } catch (e) {
            console.error("Error loading week data:", e);
        }
        this.state.loading = false;
    }

    // ─── Navigation ───────────────────────────────────────────────

    _getMonday(d) {
        const date = new Date(d);
        const day = date.getDay();
        const diff = date.getDate() - day + (day === 0 ? -6 : 1);
        return new Date(date.setDate(diff));
    }

    _formatDate(d) {
        const year = d.getFullYear();
        const month = String(d.getMonth() + 1).padStart(2, "0");
        const day = String(d.getDate()).padStart(2, "0");
        return `${year}-${month}-${day}`;
    }

    prevWeek() {
        const d = new Date(this.state.weekStart);
        d.setDate(d.getDate() - 7);
        this.state.weekStart = d;
        this._loadWeekData();
    }

    nextWeek() {
        const d = new Date(this.state.weekStart);
        d.setDate(d.getDate() + 7);
        this.state.weekStart = d;
        this._loadWeekData();
    }

    todayWeek() {
        this.state.weekStart = this._getMonday(new Date());
        this._loadWeekData();
    }

    async selectTherapist(ev) {
        this.state.selectedTherapistId = parseInt(ev.target.value);
        await this._loadWeekData();
    }

    // ─── Grid Helpers ─────────────────────────────────────────────

    getGridKey(dayDate, timeValue) {
        return `${dayDate}|${timeValue}`;
    }

    getCellAppointments(dayDate, timeValue) {
        const key = this.getGridKey(dayDate, timeValue);
        return this.state.grid[key] || [];
    }

    getCellCount(dayDate, timeValue) {
        return this.getCellAppointments(dayDate, timeValue).length;
    }

    isDayInAgenda(weekday) {
        return this.state.agendaDays.includes(weekday);
    }

    getCellClass(dayDate, timeValue, weekday) {
        if (!this.isDayInAgenda(weekday)) return "kw-cell kw-cell-disabled";
        const count = this.getCellCount(dayDate, timeValue);
        if (count >= this.state.concurrentCapacity) return "kw-cell kw-cell-full";
        if (count > 0) return "kw-cell kw-cell-partial";
        return "kw-cell kw-cell-empty";
    }

    getPatientNames(dayDate, timeValue) {
        const apts = this.getCellAppointments(dayDate, timeValue);
        return apts.map((a) => a.patient_name).join(", ");
    }

    getStateColor(state) {
        return STATE_COLORS[state] || "#9CA3AF";
    }

    getStateLabel(state) {
        return STATE_LABELS[state] || state;
    }

    // ─── Slot Modal ───────────────────────────────────────────────

    openSlotModal(dayDate, timeValue, timeLabel, weekday) {
        if (!this.isDayInAgenda(weekday)) return;
        this.state.slotModalDate = dayDate;
        this.state.slotModalTime = timeValue;
        this.state.slotModalTimeLabel = timeLabel;
        this.state.slotModalAppointments = this.getCellAppointments(dayDate, timeValue);
        this.state.showSlotModal = true;
    }

    closeSlotModal() {
        this.state.showSlotModal = false;
    }

    async changeAppointmentState(aptId, newState) {
        try {
            const result = await rpc("/kinesiology/weekly/change_state", {
                appointment_id: aptId,
                new_state: newState,
            });
            if (result && result.error) {
                this.notification.add(result.error, { type: "danger" });
                return;
            }
            const stateLabel = STATE_LABELS[newState] || newState;
            this.notification.add(`Turno marcado como "${stateLabel}".`, { type: "success" });
            // Reload week data and refresh slot modal
            await this._loadWeekData();
            // Refresh the slot modal appointments
            this.state.slotModalAppointments = this.getCellAppointments(
                this.state.slotModalDate, this.state.slotModalTime
            );
        } catch (e) {
            this.notification.add(e.message || "Error al cambiar estado.", { type: "danger" });
        }
    }

    async openChargePlus(apt) {
        this.state.showSlotModal = false;
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            name: "Cobrar Plus",
            res_model: "kinesiology.cashbox.line",
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
            context: {
                default_move_type: "income",
                default_origin: "differential",
                default_patient_id: apt.patient_id,
                default_appointment_id: apt.id,
                default_concept: `Plus sesión ${apt.session_number} - ${apt.patient_name}`,
            },
        }, {
            onClose: async () => {
                await this._loadWeekData();
            },
        });
    }

    canAddToSlot() {
        return this.state.slotModalAppointments.length < this.state.concurrentCapacity;
    }

    // ─── Create Modal ─────────────────────────────────────────────

    openCreateModal() {
        this.state.showCreateModal = true;
        this.state.createDate = this.state.slotModalDate;
        this.state.createTime = this.state.slotModalTime;
        this.state.createTimeLabel = this.state.slotModalTimeLabel;
        this.state.patientSearch = "";
        this.state.patients = [];
        this.state.selectedPatientId = null;
        this.state.selectedPatientName = "";
        this.state.patientOrders = [];
        this.state.selectedOrderId = null;
        this.state.showRecurring = false;
        this.state.recurringSessions = 10;
        this.state.recurringDays = [false, false, false, false, false, false, false];
        this.state.recurringPreview = [];
        this.closeSlotModal();
    }

    closeCreateModal() {
        this.state.showCreateModal = false;
    }

    async searchPatients(ev) {
        const query = ev.target.value;
        this.state.patientSearch = query;
        if (query.length < 2) {
            this.state.patients = [];
            return;
        }
        const result = await rpc("/kinesiology/weekly/search_patients", { query });
        this.state.patients = result;
    }

    async selectPatient(patient) {
        this.state.selectedPatientId = patient.id;
        this.state.selectedPatientName = patient.name;
        this.state.patientSearch = patient.name;
        this.state.patients = [];
        this.state.selectedOrderId = null;
        this.state.patientDni = patient.dni || '';
        this.state.patientPrestadora = patient.prestadora || '';
        this.state.patientPlan = patient.prestadora_plan || '';
        this.state.patientNumber = patient.prestadora_number || '';
        this.state.patientPhone = patient.phone || '';
        // Load patient orders
        const orders = await rpc("/kinesiology/weekly/patient_orders", {
            patient_id: patient.id,
            therapist_id: this.state.selectedTherapistId,
        });
        this.state.patientOrders = orders;
        if (orders.length === 1) {
            this.state.selectedOrderId = orders[0].id;
        }
    }

    selectOrder(orderId) {
        this.state.selectedOrderId = orderId;
    }

    // ─── Create Patient (native Odoo form) ───────────────────────

    async openCreatePatientForm() {
        this.state.showCreateModal = false;
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "res.partner",
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
            context: {
                default_is_patient: true,
                default_company_type: "person",
            },
        }, {
            onClose: async (result) => {
                if (result && result.res_id) {
                    // Auto-select the newly created patient
                    const patients = await rpc("/kinesiology/weekly/search_patients", { query: "" });
                    const newPatient = patients.find((p) => p.id === result.res_id);
                    if (newPatient) {
                        await this.selectPatient(newPatient);
                    }
                }
                this.state.showCreateModal = true;
            },
        });
    }

    // ─── Create Order (native Odoo form) ────────────────────────

    async openCreateOrderForm() {
        this.state.showCreateModal = false;
        const self = this;
        // Fetch patient insurance data so the order form opens pre-filled
        let patientCtx = {};
        if (this.state.selectedPatientId) {
            try {
                const pData = await rpc("/kinesiology/weekly/patient_insurance", {
                    patient_id: this.state.selectedPatientId,
                });
                patientCtx = pData || {};
            } catch (_e) { /* ignore */ }
        }
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "kinesiology.order",
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
            context: {
                default_patient_id: this.state.selectedPatientId,
                default_therapist_id: this.state.selectedTherapistId,
                default_is_doctor: true,
                default_prestadora_id: patientCtx.prestadora_id || false,
                default_prestadora_plan: patientCtx.prestadora_plan || '',
                default_prestadora_number: patientCtx.prestadora_number || '',
            },
        }, {
            onClose: async () => {
                // Always reload orders after form closes
                if (self.state.selectedPatientId) {
                    const orders = await rpc("/kinesiology/weekly/patient_orders", {
                        patient_id: self.state.selectedPatientId,
                        therapist_id: self.state.selectedTherapistId,
                    });
                    self.state.patientOrders = orders;
                    // Auto-select the last order (most likely the new one)
                    if (orders.length > 0) {
                        self.state.selectedOrderId = orders[orders.length - 1].id;
                    }
                }
                self.state.showCreateModal = true;
            },
        });
    }

    toggleRecurring() {
        this.state.showRecurring = !this.state.showRecurring;
        if (this.state.showRecurring) {
            // Pre-select the day of the current appointment
            const d = new Date(this.state.createDate + "T12:00:00");
            const weekday = (d.getDay() + 6) % 7; // JS Sunday=0, we want Monday=0
            this.state.recurringDays = [false, false, false, false, false, false, false];
            this.state.recurringDays[weekday] = true;
            this._computeRecurringPreview();
        }
    }

    toggleRecurringDay(dayIndex) {
        this.state.recurringDays[dayIndex] = !this.state.recurringDays[dayIndex];
        // Force reactivity
        this.state.recurringDays = [...this.state.recurringDays];
        this._computeRecurringPreview();
    }

    onRecurringSessionsChange(ev) {
        this.state.recurringSessions = parseInt(ev.target.value) || 1;
        this._computeRecurringPreview();
    }

    _computeRecurringPreview() {
        const selectedDays = [];
        for (let i = 0; i < 7; i++) {
            if (this.state.recurringDays[i]) selectedDays.push(i);
        }
        if (selectedDays.length === 0) {
            this.state.recurringPreview = [];
            return;
        }

        const preview = [];
        let current = new Date(this.state.createDate + "T12:00:00");
        let searched = 0;
        let sessionNum = 1;

        while (preview.length < this.state.recurringSessions && searched < 365) {
            const weekday = (current.getDay() + 6) % 7;
            if (selectedDays.includes(weekday)) {
                const dateStr = this._formatDate(current);
                const h = Math.floor(this.state.createTime);
                const m = Math.round((this.state.createTime % 1) * 60);
                preview.push({
                    session: sessionNum,
                    date: dateStr,
                    dateLabel: `${String(current.getDate()).padStart(2, "0")}/${String(current.getMonth() + 1).padStart(2, "0")}/${current.getFullYear()}`,
                    timeLabel: `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}`,
                });
                sessionNum++;
            }
            current.setDate(current.getDate() + 1);
            searched++;
        }
        this.state.recurringPreview = preview;
    }

    // ─── Actions ──────────────────────────────────────────────────

    async confirmAppointment() {
        if (!this.state.selectedPatientId || !this.state.selectedOrderId) {
            this.notification.add("Seleccione un paciente y una orden médica.", {
                type: "warning",
            });
            return;
        }

        if (this.state.showRecurring) {
            await this._createRecurring();
        } else {
            await this._createSingle();
        }
    }

    async _createSingle() {
        try {
            const result = await rpc("/kinesiology/weekly/create_appointment", {
                therapist_id: this.state.selectedTherapistId,
                appointment_date: this.state.createDate,
                appointment_time: this.state.createTime,
                patient_id: this.state.selectedPatientId,
                order_id: this.state.selectedOrderId,
            });
            if (result && result.error) {
                this.notification.add(result.error, { type: "danger" });
                return;
            }
            this.notification.add("Turno creado correctamente.", { type: "success" });
            this.closeCreateModal();
            await this._loadWeekData();
        } catch (e) {
            this.notification.add(e.message || "Error al crear el turno.", {
                type: "danger",
            });
        }
    }

    async _createRecurring() {
        const selectedDays = [];
        for (let i = 0; i < 7; i++) {
            if (this.state.recurringDays[i]) selectedDays.push(i);
        }
        if (selectedDays.length === 0) {
            this.notification.add("Seleccione al menos un día.", { type: "warning" });
            return;
        }

        this.state.recurringLoading = true;
        try {
            const result = await rpc("/kinesiology/weekly/create_recurring", {
                therapist_id: this.state.selectedTherapistId,
                appointment_time: this.state.createTime,
                patient_id: this.state.selectedPatientId,
                order_id: this.state.selectedOrderId,
                sessions: this.state.recurringSessions,
                selected_days: selectedDays,
                start_date: this.state.createDate,
            });
            if (result.error) {
                this.notification.add(result.error, { type: "danger" });
            } else {
                let msg = `${result.created} turnos creados.`;
                if (result.remaining > 0) {
                    msg += ` ${result.remaining} no se pudieron generar.`;
                    if (result.reason) {
                        msg += ` Motivo: ${result.reason}`;
                    }
                }
                this.notification.add(msg, {
                    type: result.remaining > 0 ? "warning" : "success",
                    sticky: result.remaining > 0,
                });
                this.closeCreateModal();
                await this._loadWeekData();
            }
        } catch (e) {
            this.notification.add(e.message || "Error al crear turnos recurrentes.", {
                type: "danger",
            });
        }
        this.state.recurringLoading = false;
    }

    // ─── Week label ───────────────────────────────────────────────

    get weekLabel() {
        const start = new Date(this.state.weekStart);
        const end = new Date(start);
        end.setDate(end.getDate() + 6);
        const s = `${String(start.getDate()).padStart(2, "0")}/${String(start.getMonth() + 1).padStart(2, "0")}`;
        const e = `${String(end.getDate()).padStart(2, "0")}/${String(end.getMonth() + 1).padStart(2, "0")}/${end.getFullYear()}`;
        return `${s} - ${e}`;
    }

    get selectedTherapistName() {
        const t = this.state.therapists.find((t) => t.id === this.state.selectedTherapistId);
        return t ? t.name : "";
    }
}

registry.category("actions").add("kinesiology_weekly_view", KinesiologyWeekly);
