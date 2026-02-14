/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";
import { _t } from "@web/core/l10n/translation";

export class ResourceDashboard extends Component {
    static template = "medical_resources.ResourceDashboard";
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");

        this.state = useState({
            loading: true,
            filterBranchId: null,
            filterSectorId: null,
            filterTypeId: null,
            branches: [],
            sectors: [],
            resourceTypes: [],
            // KPIs
            totalResources: 0,
            available: 0,
            occupied: 0,
            cleaning: 0,
            maintenance: 0,
            outOfService: 0,
            availablePct: 0,
            occupiedPct: 0,
            cleaningPct: 0,
            maintenancePct: 0,
            outOfServicePct: 0,
            // Occupation
            activeOccupations: 0,
            occupationsToday: 0,
            releasesToday: 0,
            avgOccupationHours: 0,
            // Cleaning
            pendingCleaningOrders: 0,
            inProgressCleaningOrders: 0,
            completedCleaningToday: 0,
            avgCleaningMinutes: 0,
            // Breakdowns
            byType: [],
            byBranch: [],
            // Activity
            topOccupied: [],
            recentOccupations: [],
            recentCleaningOrders: [],
        });

        onWillStart(async () => {
            await this._loadFilterOptions();
            await this._loadDashboardData();
        });
    }

    async _loadFilterOptions() {
        const [branches, sectors, types] = await Promise.all([
            this.orm.searchRead("medical.branch", [], ["name"], { order: "name" }),
            this.orm.searchRead("medical.sector", [], ["name", "branch_id"], { order: "name" }),
            this.orm.searchRead("medical.resource.type", [], ["name", "code"], { order: "name" }),
        ]);
        this.state.branches = branches;
        this.state.sectors = sectors;
        this.state.resourceTypes = types;
    }

    get filteredSectors() {
        if (!this.state.filterBranchId) return this.state.sectors;
        return this.state.sectors.filter(s => s.branch_id && s.branch_id[0] === this.state.filterBranchId);
    }

    onChangeBranch(ev) {
        this.state.filterBranchId = ev.target.value ? parseInt(ev.target.value) : null;
        this.state.filterSectorId = null;
        this._loadDashboardData();
    }

    onChangeSector(ev) {
        this.state.filterSectorId = ev.target.value ? parseInt(ev.target.value) : null;
        this._loadDashboardData();
    }

    onChangeType(ev) {
        this.state.filterTypeId = ev.target.value ? parseInt(ev.target.value) : null;
        this._loadDashboardData();
    }

    _buildResourceDomain() {
        const domain = [["active", "=", true]];
        if (this.state.filterBranchId) domain.push(["branch_id", "=", this.state.filterBranchId]);
        if (this.state.filterSectorId) domain.push(["sector_id", "=", this.state.filterSectorId]);
        if (this.state.filterTypeId) domain.push(["resource_type_id", "=", this.state.filterTypeId]);
        return domain;
    }

    async _loadDashboardData() {
        this.state.loading = true;
        const domain = this._buildResourceDomain();

        const resources = await this.orm.searchRead(
            "medical.resource", domain,
            ["name", "code", "resource_type_id", "branch_id", "sector_id",
             "operational_state", "occupation_state", "current_occupation_id", "current_patient_id"],
            { order: "branch_id, name" }
        );

        const total = resources.length;
        const available = resources.filter(r => r.occupation_state === "available" && r.operational_state === "in_service").length;
        const occupied = resources.filter(r => r.occupation_state === "occupied").length;
        const cleaning = resources.filter(r => r.occupation_state === "cleaning").length;
        const maintenance = resources.filter(r => r.operational_state === "maintenance").length;
        const outOfService = resources.filter(r => r.operational_state === "out_of_service").length;

        Object.assign(this.state, {
            totalResources: total,
            available, occupied, cleaning, maintenance, outOfService,
            availablePct: total ? Math.round((available / total) * 100) : 0,
            occupiedPct: total ? Math.round((occupied / total) * 100) : 0,
            cleaningPct: total ? Math.round((cleaning / total) * 100) : 0,
            maintenancePct: total ? Math.round((maintenance / total) * 100) : 0,
            outOfServicePct: total ? Math.round((outOfService / total) * 100) : 0,
        });

        // By type
        const typeMap = {};
        for (const r of resources) {
            const tid = r.resource_type_id[0], tn = r.resource_type_id[1];
            if (!typeMap[tid]) typeMap[tid] = { id: tid, name: tn, total: 0, available: 0, occupied: 0, cleaning: 0, maintenance: 0, outOfService: 0 };
            typeMap[tid].total++;
            if (r.occupation_state === "occupied") typeMap[tid].occupied++;
            else if (r.occupation_state === "cleaning") typeMap[tid].cleaning++;
            else if (r.operational_state === "maintenance") typeMap[tid].maintenance++;
            else if (r.operational_state === "out_of_service") typeMap[tid].outOfService++;
            else typeMap[tid].available++;
        }
        this.state.byType = Object.values(typeMap).sort((a, b) => b.total - a.total);

        // By branch
        const branchMap = {};
        for (const r of resources) {
            const bid = r.branch_id[0], bn = r.branch_id[1];
            if (!branchMap[bid]) branchMap[bid] = { id: bid, name: bn, total: 0, available: 0, occupied: 0, cleaning: 0, maintenance: 0, outOfService: 0 };
            branchMap[bid].total++;
            if (r.occupation_state === "occupied") branchMap[bid].occupied++;
            else if (r.occupation_state === "cleaning") branchMap[bid].cleaning++;
            else if (r.operational_state === "maintenance") branchMap[bid].maintenance++;
            else if (r.operational_state === "out_of_service") branchMap[bid].outOfService++;
            else branchMap[bid].available++;
        }
        this.state.byBranch = Object.values(branchMap).sort((a, b) => b.total - a.total);

        // Time-based queries
        const resourceIds = resources.map(r => r.id);
        if (!resourceIds.length) {
            Object.assign(this.state, {
                activeOccupations: 0, occupationsToday: 0, releasesToday: 0, avgOccupationHours: 0,
                pendingCleaningOrders: 0, inProgressCleaningOrders: 0, completedCleaningToday: 0, avgCleaningMinutes: 0,
                topOccupied: [], recentOccupations: [], recentCleaningOrders: [], loading: false,
            });
            return;
        }

        const today = new Date();
        today.setHours(0, 0, 0, 0);
        const todayStr = today.toISOString().slice(0, 19).replace("T", " ");
        const tomorrowStr = new Date(today.getTime() + 86400000).toISOString().slice(0, 19).replace("T", " ");
        const thirtyDaysAgo = new Date(today.getTime() - 30 * 86400000).toISOString().slice(0, 19).replace("T", " ");

        const [activeOcc, occToday, relToday, doneOcc, pendClean, ipClean, doneCleanToday, doneCleaning, recentOcc, recentClean] = await Promise.all([
            this.orm.searchRead("medical.resource.occupation",
                [["resource_id", "in", resourceIds], ["state", "=", "active"]],
                ["resource_id", "patient_id", "doctor_id", "start_datetime", "occupation_type"],
                { order: "start_datetime asc", limit: 100 }),
            this.orm.searchCount("medical.resource.occupation",
                [["resource_id", "in", resourceIds], ["start_datetime", ">=", todayStr], ["start_datetime", "<", tomorrowStr]]),
            this.orm.searchCount("medical.resource.occupation",
                [["resource_id", "in", resourceIds], ["state", "=", "done"], ["end_datetime", ">=", todayStr], ["end_datetime", "<", tomorrowStr]]),
            this.orm.searchRead("medical.resource.occupation",
                [["resource_id", "in", resourceIds], ["state", "=", "done"], ["end_datetime", ">=", thirtyDaysAgo]],
                ["duration_hours"], { limit: 500 }),
            this.orm.searchCount("medical.cleaning.order",
                [["resource_id", "in", resourceIds], ["state", "=", "pending"]]),
            this.orm.searchCount("medical.cleaning.order",
                [["resource_id", "in", resourceIds], ["state", "=", "in_progress"]]),
            this.orm.searchCount("medical.cleaning.order",
                [["resource_id", "in", resourceIds], ["state", "=", "done"], ["end_datetime", ">=", todayStr], ["end_datetime", "<", tomorrowStr]]),
            this.orm.searchRead("medical.cleaning.order",
                [["resource_id", "in", resourceIds], ["state", "=", "done"], ["end_datetime", ">=", thirtyDaysAgo]],
                ["duration_minutes"], { limit: 500 }),
            this.orm.searchRead("medical.resource.occupation",
                [["resource_id", "in", resourceIds]],
                ["resource_id", "patient_id", "state", "start_datetime", "occupation_type"],
                { order: "start_datetime desc", limit: 10 }),
            this.orm.searchRead("medical.cleaning.order",
                [["resource_id", "in", resourceIds]],
                ["name", "resource_id", "state", "cleaning_type", "requested_datetime", "assigned_to", "duration_minutes"],
                { order: "requested_datetime desc", limit: 10 }),
        ]);

        // Occupation metrics
        const validDur = doneOcc.filter(o => o.duration_hours > 0);
        Object.assign(this.state, {
            activeOccupations: activeOcc.length,
            occupationsToday: occToday,
            releasesToday: relToday,
            avgOccupationHours: validDur.length
                ? Math.round((validDur.reduce((s, o) => s + o.duration_hours, 0) / validDur.length) * 10) / 10 : 0,
        });

        // Cleaning metrics
        const validClean = doneCleaning.filter(c => c.duration_minutes > 0);
        Object.assign(this.state, {
            pendingCleaningOrders: pendClean,
            inProgressCleaningOrders: ipClean,
            completedCleaningToday: doneCleanToday,
            avgCleaningMinutes: validClean.length
                ? Math.round((validClean.reduce((s, c) => s + c.duration_minutes, 0) / validClean.length) * 10) / 10 : 0,
        });

        // Top occupied
        this.state.topOccupied = activeOcc
            .sort((a, b) => new Date(a.start_datetime) - new Date(b.start_datetime))
            .slice(0, 8)
            .map(o => ({
                ...o,
                resourceName: o.resource_id[1],
                patientName: o.patient_id ? o.patient_id[1] : "-",
                hoursElapsed: Math.round(((Date.now() - new Date(o.start_datetime).getTime()) / 3600000) * 10) / 10,
            }));

        // Recent
        this.state.recentOccupations = recentOcc.map(o => ({
            ...o,
            resourceName: o.resource_id[1],
            patientName: o.patient_id ? o.patient_id[1] : "-",
            startStr: o.start_datetime ? new Date(o.start_datetime).toLocaleString("es-AR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }) : "-",
        }));

        this.state.recentCleaningOrders = recentClean.map(c => ({
            ...c,
            resourceName: c.resource_id[1],
            assignedName: c.assigned_to ? c.assigned_to[1] : "Sin asignar",
            requestedStr: c.requested_datetime ? new Date(c.requested_datetime).toLocaleString("es-AR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }) : "-",
        }));

        this.state.loading = false;
    }

    // --- Helpers ---

    occupationTypeLabel(type) {
        const map = { internacion: "Internación", cirugia: "Cirugía", guardia: "Guardia", terapia_intensiva: "Terapia Intensiva", otro: "Otro" };
        return map[type] || type;
    }

    cleaningTypeLabel(type) {
        const map = { post_occupation: "Post-Ocupación", routine: "Rutina", deep: "Profunda", emergency: "Emergencia" };
        return map[type] || type;
    }

    stateLabel(state) {
        const map = { active: "Activa", done: "Finalizada", cancelled: "Cancelada", pending: "Pendiente", in_progress: "En Proceso" };
        return map[state] || state;
    }

    stateBadgeClass(state) {
        const map = { active: "text-bg-danger", done: "text-bg-success", cancelled: "text-bg-secondary", pending: "text-bg-warning", in_progress: "text-bg-info" };
        return map[state] || "text-bg-secondary";
    }

    typePct(row, field) {
        return row.total ? Math.round((row[field] / row.total) * 100) : 0;
    }

    // --- Navigation ---

    onClickCard(stateFilter) {
        const domain = this._buildResourceDomain();
        if (stateFilter === "available") {
            domain.push(["occupation_state", "=", "available"], ["operational_state", "=", "in_service"]);
        } else if (stateFilter === "occupied") {
            domain.push(["occupation_state", "=", "occupied"]);
        } else if (stateFilter === "cleaning") {
            domain.push(["occupation_state", "=", "cleaning"]);
        } else if (stateFilter === "maintenance") {
            domain.push(["operational_state", "=", "maintenance"]);
        } else if (stateFilter === "out_of_service") {
            domain.push(["operational_state", "=", "out_of_service"]);
        }
        this.actionService.doAction({
            type: "ir.actions.act_window",
            name: _t("Recursos"),
            res_model: "medical.resource",
            view_mode: "list,form",
            views: [[false, "list"], [false, "form"]],
            domain,
        });
    }

    onClickOccupations() {
        this.actionService.doAction({
            type: "ir.actions.act_window",
            name: _t("Ocupaciones"),
            res_model: "medical.resource.occupation",
            view_mode: "list,form",
            views: [[false, "list"], [false, "form"]],
        });
    }

    onClickCleaningOrders() {
        this.actionService.doAction({
            type: "ir.actions.act_window",
            name: _t("Órdenes de Limpieza"),
            res_model: "medical.cleaning.order",
            view_mode: "list,form",
            views: [[false, "list"], [false, "form"]],
            context: { search_default_pending: 1, search_default_in_progress: 1 },
        });
    }

    onClickFloorPlan() {
        this.actionService.doAction("medical_resources.medical_floor_plan_action");
    }

    onRefresh() {
        this._loadDashboardData();
    }
}

registry.category("actions").add("medical_resource_dashboard", ResourceDashboard);
