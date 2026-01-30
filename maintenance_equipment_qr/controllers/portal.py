from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class MaintenancePortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'maintenance_request_count' in counters:
            user = request.env.user
            values['maintenance_request_count'] = request.env['maintenance.request'].sudo().search_count([
                ('reporter_user_id', '=', user.id)
            ])
        return values

    @http.route(['/my/maintenance/requests', '/my/maintenance/requests/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_maintenance_requests(self, page=1, sortby=None, **kwargs):
        """Portal: Mis solicitudes de mantenimiento"""
        user = request.env.user
        MaintenanceRequest = request.env['maintenance.request'].sudo()
        
        domain = [('reporter_user_id', '=', user.id)]
        
        searchbar_sortings = {
            'date': {'label': 'Fecha', 'order': 'request_date desc'},
            'name': {'label': 'Nombre', 'order': 'name'},
            'stage': {'label': 'Estado', 'order': 'stage_id'},
        }
        
        if not sortby:
            sortby = 'date'
        order = searchbar_sortings[sortby]['order']
        
        request_count = MaintenanceRequest.search_count(domain)
        
        pager = portal_pager(
            url='/my/maintenance/requests',
            total=request_count,
            page=page,
            step=10,
        )
        
        requests = MaintenanceRequest.search(
            domain,
            order=order,
            limit=10,
            offset=pager['offset']
        )
        
        values = {
            'requests': requests,
            'page_name': 'maintenance_requests',
            'pager': pager,
            'default_url': '/my/maintenance/requests',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
        }
        return request.render('maintenance_equipment_qr.portal_my_maintenance_requests', values)

    @http.route('/my/maintenance/request/<int:request_id>', type='http', auth='user', website=True)
    def portal_maintenance_request_detail(self, request_id, **kwargs):
        """Portal: Detalle de una solicitud de mantenimiento"""
        user = request.env.user
        maintenance_request = request.env['maintenance.request'].sudo().browse(request_id)
        
        if not maintenance_request.exists() or maintenance_request.reporter_user_id.id != user.id:
            return request.not_found()
        
        values = {
            'maintenance_request': maintenance_request,
            'page_name': 'maintenance_request_detail',
        }
        return request.render('maintenance_equipment_qr.portal_maintenance_request_detail', values)
