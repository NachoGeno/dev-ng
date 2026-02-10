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
        });

        this._pollTimer = null;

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

    // --- Floor Selection ---

    get activeFloor() {
        return this.state.floors.find((f) => f.id === this.state.selectedFloorId) || null;
    }

    async selectFloor(floor) {
        this.state.selectedFloorId = floor.id;
        this.state.selectedResourceId = null;
        await this._loadResources();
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
        return STATE_COLORS.available;
    }

    getResourceBorderColor(resource) {
        const color = this.getResourceColor(resource);
        return color;
    }

    getResourceStyle(resource) {
        const color = this.getResourceColor(resource);
        const isOccupied = resource.occupation_state === "occupied";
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
            background: ${isOccupied ? color : "rgba(255,255,255,0.85)"};
            color: ${isOccupied ? "#fff" : "#333"};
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
            target: "current",
            context: {
                default_resource_id: resource.id,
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
        });
    }

    async onOpenForm(resource) {
        await this.actionService.doAction({
            type: "ir.actions.act_window",
            res_model: "medical.resource",
            res_id: resource.id,
            view_mode: "form",
            views: [[false, "form"]],
            target: "current",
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
            target: "current",
        });
    }

    // --- Edit Mode (drag & drop) ---

    toggleEditMode() {
        this.state.isEditMode = !this.state.isEditMode;
        this.state.selectedResourceId = null;
        if (!this.state.isEditMode) {
            this._startPolling();
        } else {
            this._stopPolling();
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

        const onMouseUp = async () => {
            document.removeEventListener("mousemove", onMouseMove);
            document.removeEventListener("mouseup", onMouseUp);
            await this.orm.write("medical.resource", [resource.id], {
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

        const onMouseUp = async () => {
            document.removeEventListener("mousemove", onMouseMove);
            document.removeEventListener("mouseup", onMouseUp);
            await this.orm.write("medical.resource", [resource.id], {
                floor_width: resource.floor_width,
                floor_height: resource.floor_height,
            });
        };

        document.addEventListener("mousemove", onMouseMove);
        document.addEventListener("mouseup", onMouseUp);
    }

    async saveEditMode() {
        this.state.isEditMode = false;
        this.state.selectedResourceId = null;
        this._startPolling();
        this.notification.add(_t("Cambios guardados"), { type: "success" });
    }

    // --- Status helpers ---

    getStatusLabel(resource) {
        if (resource.operational_state === "maintenance") return _t("Mantenimiento");
        if (resource.operational_state === "out_of_service") return _t("Fuera de Servicio");
        if (resource.occupation_state === "occupied") return _t("Ocupado");
        return _t("Disponible");
    }

    getStatusIcon(resource) {
        if (resource.operational_state === "maintenance") return "fa-wrench";
        if (resource.operational_state === "out_of_service") return "fa-ban";
        if (resource.occupation_state === "occupied") return "fa-user";
        return "fa-check-circle";
    }
}

registry.category("actions").add("medical_floor_plan", MedicalFloorPlan);
