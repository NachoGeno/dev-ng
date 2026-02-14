/** @odoo-module **/

import { Component, onWillStart, onMounted, onWillUnmount, useState, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";
import { _t } from "@web/core/l10n/translation";

const POLL_INTERVAL = 30000; // 30 seconds
const STATE_COLORS = {
    available: "#28a745",
    occupied: "#dc3545",
    cleaning: "#fd7e14",
    maintenance: "#ffc107",
    out_of_service: "#6c757d",
};

export class MedicalFloorPlan extends Component {
    static template = "medical_resources.FloorPlan";
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
        this.notification = useService("notification");
        this.dialogService = useService("dialog");
        this.mapRef = useRef("floor-map-ref");

        this.state = useState({
            floors: [],
            selectedFloorId: null,
            resources: [],
            isEditMode: false,
            dragging: null,
            resizing: null,
            selectedResourceId: null,
            filterBranchId: null,
            filterSectorId: null,
        });

        this._pollTimer = null;
        this._editSnapshot = {};
        this._pendingChanges = {};

        onWillStart(async () => {
            await this._loadFloors();
        });

        onMounted(() => {
            this._startPolling();
        });

        onWillUnmount(() => {
            this._stopPolling();
        });
    }

    // --- Data Loading ---

    async _loadFloors() {
        const floors = await this.orm.searchRead(
            "medical.resource.floor",
            [["active", "=", true]],
            ["name", "sequence", "branch_id", "sector_id", "background_image", "background_color", "resource_count"],
            { order: "sequence, name" }
        );
        this.state.floors = floors;
        if (floors.length && !this.state.selectedFloorId) {
            this.state.selectedFloorId = floors[0].id;
            await this._loadResources();
        } else if (this.state.selectedFloorId) {
            await this._loadResources();
        }
    }

    async _loadResources() {
        if (!this.state.selectedFloorId) {
            this.state.resources = [];
            return;
        }
        const resources = await this.orm.searchRead(
            "medical.resource",
            [["floor_id", "=", this.state.selectedFloorId]],
            [
                "name", "code", "resource_type_id",
                "operational_state", "occupation_state",
                "current_patient_id", "current_occupation_id",
                "cleaning_order_id",
                "position_h", "position_v", "floor_width", "floor_height",
                "shape", "display_color", "parent_id",
            ],
            { order: "name" }
        );
        this.state.resources = resources;
    }

    // --- Polling ---

    _startPolling() {
        this._stopPolling();
        this._pollTimer = setInterval(async () => {
            if (!this.state.isEditMode) {
                await this._loadResources();
            }
        }, POLL_INTERVAL);
    }

    _stopPolling() {
        if (this._pollTimer) {
            clearInterval(this._pollTimer);
            this._pollTimer = null;
        }
    }

    // --- Filters ---

    get branches() {
        const map = new Map();
        for (const f of this.state.floors) {
            if (f.branch_id && !map.has(f.branch_id[0])) {
                map.set(f.branch_id[0], f.branch_id[1]);
            }
        }
        return [...map.entries()].map(([id, name]) => ({ id, name }));
    }

    get sectors() {
        const map = new Map();
        for (const f of this.state.floors) {
            if (f.sector_id) {
                if (this.state.filterBranchId && f.branch_id[0] !== this.state.filterBranchId) continue;
                if (!map.has(f.sector_id[0])) {
                    map.set(f.sector_id[0], f.sector_id[1]);
                }
            }
        }
        return [...map.entries()].map(([id, name]) => ({ id, name }));
    }

    get filteredFloors() {
        return this.state.floors.filter((f) => {
            if (this.state.filterBranchId && f.branch_id[0] !== this.state.filterBranchId) return false;
            if (this.state.filterSectorId && (!f.sector_id || f.sector_id[0] !== this.state.filterSectorId)) return false;
            return true;
        });
    }

    onFilterBranch(ev) {
        const val = ev.target.value;
        this.state.filterBranchId = val ? parseInt(val) : null;
        this.state.filterSectorId = null;
        // Auto-select first visible floor
        const visible = this.filteredFloors;
        if (visible.length && (!this.state.selectedFloorId || !visible.find(f => f.id === this.state.selectedFloorId))) {
            this.selectFloor(visible[0]);
        }
    }

    onFilterSector(ev) {
        const val = ev.target.value;
        this.state.filterSectorId = val ? parseInt(val) : null;
        const visible = this.filteredFloors;
        if (visible.length && (!this.state.selectedFloorId || !visible.find(f => f.id === this.state.selectedFloorId))) {
            this.selectFloor(visible[0]);
        }
    }

    // --- Floor Selection ---

    get activeFloor() {
        return this.state.floors.find((f) => f.id === this.state.selectedFloorId) || null;
    }

    async selectFloor(floor) {
        this.state.selectedFloorId = floor.id;
        this.state.selectedResourceId = null;
        await this._loadResources();
    }

    // --- Quick Create Resource ---

    async onCreateResource() {
        const floor = this.activeFloor;
        if (!floor) return;
        const context = {
            default_floor_id: floor.id,
            default_branch_id: floor.branch_id[0],
        };
        if (floor.sector_id) {
            context.default_sector_id = floor.sector_id[0];
        }
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "medical.resource",
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
            context,
        }, {
            onClose: async () => {
                await this._loadFloors();
            },
        });
    }

    // --- Resource Colors ---

    getResourceColor(resource) {
        if (resource.display_color) {
            return resource.display_color;
        }
        if (resource.operational_state === "maintenance") {
            return STATE_COLORS.maintenance;
        }
        if (resource.operational_state === "out_of_service") {
            return STATE_COLORS.out_of_service;
        }
        if (resource.occupation_state === "occupied") {
            return STATE_COLORS.occupied;
        }
        if (resource.occupation_state === "cleaning") {
            return STATE_COLORS.cleaning;
        }
        return STATE_COLORS.available;
    }

    getResourceBorderColor(resource) {
        const color = this.getResourceColor(resource);
        return color;
    }

    getResourceStyle(resource) {
        const color = this.getResourceColor(resource);
        const isFilled = resource.occupation_state === "occupied" || resource.occupation_state === "cleaning";
        const isSelected = this.state.selectedResourceId === resource.id;
        const borderRadius = resource.shape === "round" ? "50%" : "8px";
        return `
            position: absolute;
            left: ${resource.position_h}px;
            top: ${resource.position_v}px;
            width: ${resource.floor_width}px;
            height: ${resource.floor_height}px;
            border: 3px solid ${color};
            border-radius: ${borderRadius};
            background: ${isFilled ? color : "rgba(255,255,255,0.85)"};
            color: ${isFilled ? "#fff" : "#333"};
            cursor: pointer;
            user-select: none;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            font-size: 11px;
            text-align: center;
            overflow: hidden;
            box-shadow: ${isSelected ? "0 0 0 3px rgba(0,123,255,0.5)" : "0 1px 3px rgba(0,0,0,0.15)"};
            transition: box-shadow 0.15s;
            z-index: ${isSelected ? 10 : 1};
        `;
    }

    // --- Resource Interaction ---

    onClickResource(resource, ev) {
        ev.stopPropagation();
        if (this.state.isEditMode) {
            this.state.selectedResourceId = resource.id;
            return;
        }
        this.state.selectedResourceId =
            this.state.selectedResourceId === resource.id ? null : resource.id;
    }

    onClickFloorMap() {
        if (!this.state.isEditMode) {
            this.state.selectedResourceId = null;
        }
    }

    get selectedResource() {
        if (!this.state.selectedResourceId) return null;
        return this.state.resources.find((r) => r.id === this.state.selectedResourceId) || null;
    }

    // --- Actions ---

    async onOccupy(resource) {
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "medical.resource.occupation",
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
            context: {
                default_resource_id: resource.id,
            },
        }, {
            onClose: async () => {
                await this._loadResources();
            },
        });
    }

    async onRelease(resource) {
        try {
            await this.orm.call("medical.resource", "action_release", [resource.id]);
            this.notification.add(_t("Recurso liberado correctamente"), { type: "success" });
            await this._loadResources();
            this.state.selectedResourceId = null;
        } catch (e) {
            this.notification.add(e.data?.message || _t("Error al liberar recurso"), { type: "danger" });
        }
    }

    async onTransfer(resource) {
        if (!resource.current_occupation_id) return;
        const occupationId = resource.current_occupation_id[0];
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "medical.resource.transfer",
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
            context: {
                default_occupation_id: occupationId,
            },
        }, {
            onClose: async () => {
                await this._loadResources();
            },
        });
    }

    async onOpenForm(resource) {
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "medical.resource",
            res_id: resource.id,
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
        }, {
            onClose: async () => {
                await this._loadResources();
            },
        });
    }

    async onOpenOccupation(resource) {
        if (!resource.current_occupation_id) return;
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "medical.resource.occupation",
            res_id: resource.current_occupation_id[0],
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
        }, {
            onClose: async () => {
                await this._loadResources();
            },
        });
    }

    // --- Operational State ---

    async onSetMaintenance(resource) {
        await this.orm.write("medical.resource", [resource.id], { operational_state: "maintenance" });
        this.notification.add(_t("Recurso en mantenimiento"), { type: "warning" });
        await this._loadResources();
    }

    async onSetOutOfService(resource) {
        await this.orm.write("medical.resource", [resource.id], { operational_state: "out_of_service" });
        this.notification.add(_t("Recurso fuera de servicio"), { type: "danger" });
        await this._loadResources();
    }

    async onSetInService(resource) {
        await this.orm.write("medical.resource", [resource.id], { operational_state: "in_service" });
        this.notification.add(_t("Recurso vuelto a servicio"), { type: "success" });
        await this._loadResources();
    }

    // --- Cleaning Actions ---

    async onOpenCleaningOrder(resource) {
        if (!resource.cleaning_order_id) return;
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "medical.cleaning.order",
            res_id: resource.cleaning_order_id[0],
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
        }, {
            onClose: async () => {
                await this._loadResources();
            },
        });
    }

    async onCompleteCleaning(resource) {
        if (!resource.cleaning_order_id) return;
        await this.orm.call("medical.cleaning.order", "action_start", [resource.cleaning_order_id[0]]).catch(() => {});
        await this.orm.call("medical.cleaning.order", "action_done", [resource.cleaning_order_id[0]]);
        this.notification.add(_t("Limpieza completada. Recurso disponible."), { type: "success" });
        await this._loadResources();
    }

    async onRequestCleaning(resource) {
        const orderId = await this.orm.create("medical.cleaning.order", [{
            resource_id: resource.id,
            cleaning_type: "routine",
        }]);
        this.notification.add(_t("Orden de limpieza creada"), { type: "info" });
        await this._loadResources();
        // Open the order in a modal so the user can set type, priority, assign, etc.
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "medical.cleaning.order",
            res_id: orderId,
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
        }, {
            onClose: async () => {
                await this._loadResources();
            },
        });
    }

    // --- Edit Mode (drag & drop) ---

    toggleEditMode() {
        if (!this.state.isEditMode) {
            // Entering edit mode: snapshot current state
            this._editSnapshot = {};
            this._pendingChanges = {};
            for (const r of this.state.resources) {
                this._editSnapshot[r.id] = {
                    position_h: r.position_h,
                    position_v: r.position_v,
                    floor_width: r.floor_width,
                    floor_height: r.floor_height,
                    shape: r.shape,
                    display_color: r.display_color,
                };
            }
            this.state.isEditMode = true;
            this.state.selectedResourceId = null;
            this._stopPolling();
        } else {
            // Cancelling: restore snapshot
            for (const r of this.state.resources) {
                const snap = this._editSnapshot[r.id];
                if (snap) {
                    Object.assign(r, snap);
                }
            }
            this._editSnapshot = {};
            this._pendingChanges = {};
            this.state.isEditMode = false;
            this.state.selectedResourceId = null;
            this._startPolling();
            this.notification.add(_t("Cambios descartados"), { type: "warning" });
        }
    }

    onMouseDownResource(resource, ev) {
        if (!this.state.isEditMode) return;
        ev.preventDefault();
        ev.stopPropagation();
        this.state.selectedResourceId = resource.id;

        const mapEl = this.mapRef.el;
        if (!mapEl) return;
        const mapRect = mapEl.getBoundingClientRect();

        const startX = ev.clientX;
        const startY = ev.clientY;
        const origH = resource.position_h;
        const origV = resource.position_v;

        const onMouseMove = (moveEv) => {
            const dx = moveEv.clientX - startX;
            const dy = moveEv.clientY - startY;
            resource.position_h = Math.max(0, origH + dx);
            resource.position_v = Math.max(0, origV + dy);
        };

        const onMouseUp = () => {
            document.removeEventListener("mousemove", onMouseMove);
            document.removeEventListener("mouseup", onMouseUp);
            this._trackChange(resource.id, {
                position_h: resource.position_h,
                position_v: resource.position_v,
            });
        };

        document.addEventListener("mousemove", onMouseMove);
        document.addEventListener("mouseup", onMouseUp);
    }

    onResizeMouseDown(resource, ev) {
        if (!this.state.isEditMode) return;
        ev.preventDefault();
        ev.stopPropagation();

        const startX = ev.clientX;
        const startY = ev.clientY;
        const origW = resource.floor_width;
        const origH = resource.floor_height;

        const onMouseMove = (moveEv) => {
            const dx = moveEv.clientX - startX;
            const dy = moveEv.clientY - startY;
            resource.floor_width = Math.max(40, origW + dx);
            resource.floor_height = Math.max(40, origH + dy);
        };

        const onMouseUp = () => {
            document.removeEventListener("mousemove", onMouseMove);
            document.removeEventListener("mouseup", onMouseUp);
            this._trackChange(resource.id, {
                floor_width: resource.floor_width,
                floor_height: resource.floor_height,
            });
        };

        document.addEventListener("mousemove", onMouseMove);
        document.addEventListener("mouseup", onMouseUp);
    }

    _trackChange(resourceId, vals) {
        if (!this._pendingChanges[resourceId]) {
            this._pendingChanges[resourceId] = {};
        }
        Object.assign(this._pendingChanges[resourceId], vals);
    }

    async saveEditMode() {
        const entries = Object.entries(this._pendingChanges);
        for (const [idStr, vals] of entries) {
            await this.orm.write("medical.resource", [parseInt(idStr)], vals);
        }
        this._editSnapshot = {};
        this._pendingChanges = {};
        this.state.isEditMode = false;
        this.state.selectedResourceId = null;
        this._startPolling();
        this.notification.add(_t("Cambios guardados"), { type: "success" });
    }

    // --- Edit panel helpers ---

    get editSelectedResource() {
        if (!this.state.isEditMode || !this.state.selectedResourceId) return null;
        return this.state.resources.find((r) => r.id === this.state.selectedResourceId) || null;
    }

    onChangeWidth(ev) {
        const resource = this.editSelectedResource;
        if (!resource) return;
        const val = Math.max(30, parseInt(ev.target.value) || 80);
        resource.floor_width = val;
        this._trackChange(resource.id, { floor_width: val });
    }

    onChangeHeight(ev) {
        const resource = this.editSelectedResource;
        if (!resource) return;
        const val = Math.max(30, parseInt(ev.target.value) || 80);
        resource.floor_height = val;
        this._trackChange(resource.id, { floor_height: val });
    }

    onChangeShape(ev) {
        const resource = this.editSelectedResource;
        if (!resource) return;
        const val = ev.target.value;
        resource.shape = val;
        this._trackChange(resource.id, { shape: val });
    }

    onChangeColor(ev) {
        const resource = this.editSelectedResource;
        if (!resource) return;
        const val = ev.target.value;
        resource.display_color = val;
        this._trackChange(resource.id, { display_color: val });
    }

    onClearColor() {
        const resource = this.editSelectedResource;
        if (!resource) return;
        resource.display_color = false;
        this._trackChange(resource.id, { display_color: false });
    }

    // --- Status helpers ---

    getStatusLabel(resource) {
        if (resource.operational_state === "maintenance") return _t("Mantenimiento");
        if (resource.operational_state === "out_of_service") return _t("Fuera de Servicio");
        if (resource.occupation_state === "occupied") return _t("Ocupado");
        if (resource.occupation_state === "cleaning") return _t("En Limpieza");
        return _t("Disponible");
    }

    getStatusIcon(resource) {
        if (resource.operational_state === "maintenance") return "fa-wrench";
        if (resource.operational_state === "out_of_service") return "fa-ban";
        if (resource.occupation_state === "occupied") return "fa-user";
        if (resource.occupation_state === "cleaning") return "fa-broom";
        return "fa-check-circle";
    }
}

registry.category("actions").add("medical_floor_plan", MedicalFloorPlan);
