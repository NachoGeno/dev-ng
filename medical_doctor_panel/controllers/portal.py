# -*- coding: utf-8 -*-
from odoo import http, fields
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class DoctorPortalController(CustomerPortal):

    @http.route('/my/doctor', type='http', auth='user', website=True)
    def doctor_home(self, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        Interconsultation = request.env['medical.interconsultation'].sudo()
        Appointment = request.env['medical.appointment'].sudo()
        Episode = request.env['medical.episode'].sudo()

        pending_ics = Interconsultation.search([
            ('specialty_id', 'in', partner.specialty_ids.ids),
            ('state', '=', 'notified'),
        ], order='id desc')

        my_ics = Interconsultation.search([
            ('consulting_doctor_id', '=', partner.id),
            ('state', '=', 'accepted'),
        ], order='id desc')

        today = fields.Date.today()
        today_appointments = Appointment.search([
            ('doctor_id', '=', partner.id),
            ('appointment_date', '=', today),
            ('state', 'not in', ('canceled', 'done', 'no_show')),
        ], order='appointment_time asc')

        open_episodes = Episode.search([
            ('doctor_id', '=', partner.id),
            ('state', 'in', ('draft', 'in_progress', 'awaiting_signature')),
        ], order='date_start desc')

        values = {
            'partner': partner,
            'pending_ics': pending_ics,
            'my_ics': my_ics,
            'today_appointments': today_appointments,
            'open_episodes': open_episodes,
            'page_name': 'doctor_home',
        }
        return request.render('medical_doctor_panel.portal_doctor_home', values)

    @http.route('/my/episode/<int:episode_id>', type='http', auth='user', website=True)
    def doctor_episode(self, episode_id, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        episode = request.env['medical.episode'].sudo().browse(episode_id)
        if not episode.exists():
            return request.not_found()

        ic_doctors = (
            episode.interconsultation_ids.mapped('consulting_doctor_id')
            | episode.interconsultation_ids.mapped('requesting_doctor_id')
        )
        if partner not in (episode.doctor_id | ic_doctors):
            return request.redirect('/my/doctor')

        error = request.params.get('error', '')

        is_episode_doctor = (episode.doctor_id.id == partner.id)
        episode_active = episode.state in ('draft', 'in_progress')

        specialties = request.env['medical.specialty'].sudo().search([], order='name')

        indication_types = request.env['medical.indication']._fields['indication_type'].selection
        order_types = request.env['medical.order']._fields['order_type'].selection
        route_options = request.env['medical.indication']._fields['route'].selection
        frequency_options = request.env['medical.indication']._fields['frequency'].selection
        diet_types = request.env['medical.indication']._fields['diet_type'].selection

        values = {
            'partner': partner,
            'episode': episode,
            'is_episode_doctor': is_episode_doctor,
            'episode_active': episode_active,
            'specialties': specialties,
            'indication_types': indication_types,
            'order_types': order_types,
            'route_options': route_options,
            'frequency_options': frequency_options,
            'diet_types': diet_types,
            'evolutions': episode.evolution_ids.sorted('date', reverse=True),
            'diagnoses': episode.diagnosis_ids,
            'indications': episode.indication_ids.filtered(
                lambda i: i.state not in ('suspended', 'cancelled')
            ),
            'orders': episode.order_ids.filtered(
                lambda o: o.state != 'cancelled'
            ),
            'interconsultations': episode.interconsultation_ids,
            'error': error,
            'page_name': 'doctor_episode',
        }
        return request.render('medical_doctor_panel.portal_doctor_episode', values)

    @http.route(
        '/my/interconsultation/<int:ic_id>/accept',
        type='http', auth='user', website=True, methods=['POST'],
    )
    def ic_accept(self, ic_id, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        ic = request.env['medical.interconsultation'].sudo().browse(ic_id)
        if not ic.exists() or ic.state != 'notified':
            return request.redirect('/my/doctor')

        if ic.specialty_id not in partner.specialty_ids:
            return request.redirect('/my/doctor')

        ic.write({
            'state': 'accepted',
            'consulting_doctor_id': partner.id,
        })
        return request.redirect(f'/my/episode/{ic.episode_id.id}')

    @http.route(
        '/my/interconsultation/<int:ic_id>/respond',
        type='http', auth='user', website=True, methods=['POST'],
    )
    def ic_respond(self, ic_id, response='', **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        ic = request.env['medical.interconsultation'].sudo().browse(ic_id)
        if not ic.exists() or ic.state != 'accepted':
            return request.redirect('/my/doctor')

        if ic.consulting_doctor_id != partner:
            return request.redirect(f'/my/episode/{ic.episode_id.id}')

        if not response or not response.strip():
            return request.redirect(
                f'/my/episode/{ic.episode_id.id}?error=empty_response'
            )

        response_html = '<p>' + response.strip().replace('\n', '<br/>') + '</p>'

        ic.write({
            'state': 'responded',
            'response': response_html,
            'response_date': fields.Datetime.now(),
        })

        if ic.clinical_record_id:
            ic.clinical_record_id.log_event(
                'interconsultation_responded',
                f'Interconsulta respondida (portal) - {ic.specialty_id.name}',
                f'Interconsultante: {partner.name}',
                ref_model='medical.interconsultation',
                ref_id=ic.id,
            )

        return request.redirect(f'/my/episode/{ic.episode_id.id}')

    @http.route(
        '/my/interconsultation/<int:ic_id>/close',
        type='http', auth='user', website=True, methods=['POST'],
    )
    def ic_close(self, ic_id, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        ic = request.env['medical.interconsultation'].sudo().browse(ic_id)
        if not ic.exists() or ic.state != 'responded':
            return request.redirect('/my/doctor')

        if partner not in (ic.requesting_doctor_id | ic.episode_id.doctor_id):
            return request.redirect(f'/my/episode/{ic.episode_id.id}')

        ic.write({'state': 'closed'})
        return request.redirect(f'/my/episode/{ic.episode_id.id}')

    @http.route(
        '/my/episode/<int:episode_id>/add_indication',
        type='http', auth='user', website=True, methods=['POST'],
    )
    def episode_add_indication(self, episode_id, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        episode = request.env['medical.episode'].sudo().browse(episode_id)
        if not episode.exists() or episode.doctor_id.id != partner.id:
            return request.redirect('/my/doctor')

        if episode.state not in ('draft', 'in_progress'):
            return request.redirect(f'/my/episode/{episode_id}')

        indication_type = kw.get('indication_type', 'medication')
        description = (kw.get('description') or '').strip()
        if not description:
            return request.redirect(f'/my/episode/{episode_id}?error=empty_indication')

        vals = {
            'episode_id': episode.id,
            'author_id': request.env.user.id,
            'indication_type': indication_type,
            'description': description,
            'priority': kw.get('priority', 'normal'),
            'date': fields.Datetime.now(),
        }
        if kw.get('drug_name'):
            vals['drug_name'] = kw['drug_name'].strip()
        if kw.get('dose'):
            vals['dose'] = kw['dose'].strip()
        if kw.get('route'):
            vals['route'] = kw['route']
        if kw.get('frequency'):
            vals['frequency'] = kw['frequency']
        if kw.get('diet_type'):
            vals['diet_type'] = kw['diet_type']

        request.env['medical.indication'].sudo().create(vals)
        return request.redirect(f'/my/episode/{episode_id}')

    @http.route(
        '/my/episode/<int:episode_id>/add_order',
        type='http', auth='user', website=True, methods=['POST'],
    )
    def episode_add_order(self, episode_id, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        episode = request.env['medical.episode'].sudo().browse(episode_id)
        if not episode.exists() or episode.doctor_id.id != partner.id:
            return request.redirect('/my/doctor')

        if episode.state not in ('draft', 'in_progress'):
            return request.redirect(f'/my/episode/{episode_id}')

        order_type = kw.get('order_type', 'other')
        description = (kw.get('description') or '').strip()
        if not description:
            return request.redirect(f'/my/episode/{episode_id}?error=empty_order')

        vals = {
            'episode_id': episode.id,
            'patient_id': episode.patient_id.id,
            'requesting_doctor_id': partner.id,
            'order_type': order_type,
            'priority': kw.get('priority', 'normal'),
            'description': description,
        }
        if kw.get('presumptive_diagnosis'):
            vals['presumptive_diagnosis'] = kw['presumptive_diagnosis'].strip()
        if order_type == 'interconsultation' and kw.get('specialty_id'):
            try:
                vals['specialty_id'] = int(kw['specialty_id'])
            except (ValueError, TypeError):
                pass

        order = request.env['medical.order'].sudo().create(vals)

        if order_type == 'interconsultation' and vals.get('specialty_id'):
            order.action_request()

        return request.redirect(f'/my/episode/{episode_id}')

    @http.route(
        '/my/episode/<int:episode_id>/add_evolution',
        type='http', auth='user', website=True, methods=['POST'],
    )
    def episode_add_evolution(self, episode_id, content='', **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        episode = request.env['medical.episode'].sudo().browse(episode_id)
        if not episode.exists():
            return request.not_found()

        ic_doctors = (
            episode.interconsultation_ids.mapped('consulting_doctor_id')
            | episode.interconsultation_ids.mapped('requesting_doctor_id')
        )
        if partner not in (episode.doctor_id | ic_doctors):
            return request.redirect('/my/doctor')

        if not content or not content.strip():
            return request.redirect(
                f'/my/episode/{episode_id}?error=empty_evolution'
            )

        content_html = '<p>' + content.strip().replace('\n', '<br/>') + '</p>'

        request.env['medical.evolution'].sudo().create({
            'episode_id': episode.id,
            'author_id': request.env.user.id,
            'date': fields.Datetime.now(),
            'content': content_html,
        })

        return request.redirect(f'/my/episode/{episode_id}')

    @http.route(
        '/my/episode/<int:episode_id>/start',
        type='http', auth='user', website=True, methods=['POST'],
    )
    def episode_start(self, episode_id, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        episode = request.env['medical.episode'].sudo().browse(episode_id)
        if not episode.exists() or episode.doctor_id != partner:
            return request.redirect('/my/doctor')

        if episode.state == 'draft':
            episode.action_start()

        return request.redirect(f'/my/episode/{episode_id}')

    @http.route(
        '/my/episode/<int:episode_id>/sign',
        type='http', auth='user', website=True, methods=['POST'],
    )
    def episode_sign(self, episode_id, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        episode = request.env['medical.episode'].sudo().browse(episode_id)
        if not episode.exists() or episode.doctor_id != partner:
            return request.redirect('/my/doctor')

        if episode.state == 'in_progress':
            episode.write({'state': 'awaiting_signature'})

        if episode.state == 'awaiting_signature':
            episode._do_sign()

        return request.redirect(f'/my/episode/{episode_id}')

    @http.route(
        '/my/episode/<int:episode_id>/close',
        type='http', auth='user', website=True, methods=['POST'],
    )
    def episode_close(self, episode_id, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        episode = request.env['medical.episode'].sudo().browse(episode_id)
        if not episode.exists() or episode.doctor_id != partner:
            return request.redirect('/my/doctor')

        if episode.state == 'signed':
            episode.action_close()

        return request.redirect(f'/my/episode/{episode_id}')

    @http.route(
        '/my/episode/<int:episode_id>/download_hc',
        type='http', auth='user', website=True,
    )
    def episode_download_hc(self, episode_id, **kw):
        partner = request.env.user.partner_id
        if not partner.is_doctor:
            return request.redirect('/my')

        episode = request.env['medical.episode'].sudo().browse(episode_id)
        if not episode.exists():
            return request.not_found()

        ic_doctors = (
            episode.interconsultation_ids.mapped('consulting_doctor_id')
            | episode.interconsultation_ids.mapped('requesting_doctor_id')
        )
        if partner not in (episode.doctor_id | ic_doctors):
            return request.redirect('/my/doctor')

        cr = episode.clinical_record_id
        if not cr:
            return request.redirect(f'/my/episode/{episode_id}?error=no_hc')

        pdf = request.env.ref(
            'medical_clinical_record.action_report_clinical_record'
        ).sudo()._render_qweb_pdf([cr.id])[0]

        pdfhttpheaders = [
            ('Content-Type', 'application/pdf'),
            ('Content-Length', len(pdf)),
            ('Content-Disposition', f'attachment; filename="HC_{cr.patient_id.name}.pdf"'),
        ]
        return request.make_response(pdf, headers=pdfhttpheaders)
