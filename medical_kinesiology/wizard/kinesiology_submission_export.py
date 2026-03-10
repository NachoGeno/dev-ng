import io
import base64
import zipfile
import logging
from datetime import datetime as dt_datetime
from odoo import models, fields, api
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

try:
    import xlsxwriter
except ImportError:
    _logger.warning('xlsxwriter no está instalado. pip install xlsxwriter')
    xlsxwriter = None

try:
    from PyPDF2 import PdfMerger
except ImportError:
    try:
        from pypdf import PdfMerger
    except ImportError:
        PdfMerger = None
        _logger.warning('PyPDF2/pypdf no está instalado. pip install PyPDF2')


class KinesiologySubmissionExport(models.TransientModel):
    _name = 'kinesiology.submission.export'
    _description = 'Exportar Presentaciones a Excel + ZIP'

    submission_ids = fields.Many2many(
        'kinesiology.submission', string='Presentaciones',
        readonly=True,
    )
    submission_count = fields.Integer(
        'Cantidad', compute='_compute_submission_count',
    )
    prestadora_id = fields.Many2one(
        'medical.prestadora', string='ART / Obra Social',
        compute='_compute_prestadora', store=True,
    )
    art_config_id = fields.Many2one(
        'kinesiology.art.config', string='Config. ART',
        compute='_compute_prestadora', store=True,
    )

    # ─── Archivos generados ──────────────────────────────────────────
    excel_file = fields.Binary('Archivo Excel', readonly=True)
    excel_filename = fields.Char('Nombre Excel', readonly=True)
    zip_file = fields.Binary('Archivo ZIP', readonly=True)
    zip_filename = fields.Char('Nombre ZIP', readonly=True)
    generated = fields.Boolean('Generado', default=False)

    @api.depends('submission_ids')
    def _compute_submission_count(self):
        for rec in self:
            rec.submission_count = len(rec.submission_ids)

    @api.depends('submission_ids.prestadora_id')
    def _compute_prestadora(self):
        for rec in self:
            prestadoras = rec.submission_ids.mapped('prestadora_id')
            if len(prestadoras) == 1:
                rec.prestadora_id = prestadoras[0]
                art_config = self.env['kinesiology.art.config'].search([
                    ('prestadora_id', '=', prestadoras[0].id),
                ], limit=1)
                rec.art_config_id = art_config or False
            else:
                rec.prestadora_id = False
                rec.art_config_id = False

    def action_generate(self):
        """Genera Excel y ZIP de documentación."""
        self.ensure_one()
        if not self.submission_ids:
            raise UserError('No hay presentaciones seleccionadas.')

        if not xlsxwriter:
            raise UserError(
                'La librería xlsxwriter no está instalada. '
                'Ejecute: pip install xlsxwriter'
            )

        # Generar Excel
        excel_data, excel_name = self._generate_excel()
        # Generar ZIP con documentación
        zip_data, zip_name = self._generate_zip()

        self.write({
            'excel_file': base64.b64encode(excel_data),
            'excel_filename': excel_name,
            'zip_file': base64.b64encode(zip_data),
            'zip_filename': zip_name,
            'generated': True,
        })

        # Marcar las presentaciones en estado 'complete' como 'sent' (facturadas)
        to_send = self.submission_ids.filtered(lambda s: s.state == 'complete')
        if to_send:
            to_send.write({'state': 'sent'})

        return {
            'type': 'ir.actions.act_window',
            'name': 'Exportar Presentaciones',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }

    # ─── Excel generation ─────────────────────────────────────────────

    def _get_column_definitions(self):
        """Devuelve las columnas activas según la config ART o default."""
        all_columns = [
            ('col_apellido_nombre', 'APELLIDO Y NOMBRE', self._get_patient_name),
            ('col_fecha_prestacion', 'FECHA PRESTACIÓN', self._get_fecha_prestacion),
            ('col_dni', 'DNI', self._get_dni),
            ('col_siniestro', 'N° SINIESTRO', self._get_siniestro),
            ('col_cod_prestacion', 'CÓD. PRESTACIÓN', self._get_cod_prestacion),
            ('col_nro_autorizacion', 'N° AUTORIZACIÓN', self._get_nro_autorizacion),
            ('col_primera_sesion', '1RA SESIÓN', self._get_primera_sesion),
            ('col_ultima_sesion', 'ÚLTIMA SESIÓN', self._get_ultima_sesion),
            ('col_cantidad', 'CANTIDAD', self._get_cantidad),
            ('col_importe_unitario', 'IMPORTE UNITARIO', self._get_importe_unitario),
            ('col_total', 'TOTAL', self._get_total),
        ]

        config = self.art_config_id
        if config:
            return [
                (field, header, getter)
                for field, header, getter in all_columns
                if getattr(config, field, True)
            ]
        return all_columns

    def _generate_excel(self):
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet('Detalle')

        # Formatos
        header_fmt = workbook.add_format({
            'bold': True,
            'bg_color': '#F57C00',
            'font_color': 'white',
            'border': 1,
            'text_wrap': True,
            'valign': 'vcenter',
            'align': 'center',
        })
        date_fmt = workbook.add_format({
            'num_format': 'dd/mm/yyyy',
            'border': 1,
        })
        money_fmt = workbook.add_format({
            'num_format': '$ #,##0.00',
            'border': 1,
        })
        text_fmt = workbook.add_format({
            'border': 1,
        })
        number_fmt = workbook.add_format({
            'border': 1,
            'align': 'center',
        })
        total_money_fmt = workbook.add_format({
            'num_format': '$ #,##0.00',
            'border': 1,
            'bold': True,
        })

        columns = self._get_column_definitions()

        # Headers
        for col_idx, (_, header, _) in enumerate(columns):
            worksheet.write(0, col_idx, header, header_fmt)
            worksheet.set_column(col_idx, col_idx, 18)

        # Data rows
        grand_total = 0.0
        for row_idx, submission in enumerate(self.submission_ids, start=1):
            order = submission.order_id
            for col_idx, (field, header, getter) in enumerate(columns):
                value = getter(submission, order)
                if 'FECHA' in header or 'SESIÓN' in header:
                    if value:
                        # xlsxwriter needs datetime.datetime, not datetime.date
                        dt_val = dt_datetime(value.year, value.month, value.day)
                        worksheet.write_datetime(row_idx, col_idx, dt_val, date_fmt)
                    else:
                        worksheet.write(row_idx, col_idx, '', text_fmt)
                elif 'IMPORTE' in header or header == 'TOTAL':
                    worksheet.write_number(row_idx, col_idx, value or 0.0, money_fmt)
                elif 'CANTIDAD' in header or 'AUTORIZACIÓN' in header:
                    worksheet.write_number(row_idx, col_idx, value or 0, number_fmt)
                else:
                    worksheet.write(row_idx, col_idx, value or '', text_fmt)

            row_total = (order.unit_price or 0.0) * (order.done_sessions or 0)
            grand_total += row_total

        # Fila de total general
        total_row = len(self.submission_ids) + 1
        total_col = None
        for col_idx, (field, header, _) in enumerate(columns):
            if header == 'TOTAL':
                total_col = col_idx
                break
        if total_col is not None:
            worksheet.write_number(total_row, total_col, grand_total, total_money_fmt)

        workbook.close()
        output.seek(0)

        prestadora_name = self.prestadora_id.sigla or self.prestadora_id.name or 'Presentacion'
        prestadora_name = prestadora_name.replace(' ', '_').replace('/', '-')
        today_str = fields.Date.today().strftime('%Y-%m')
        filename = f'Detalle_{prestadora_name}_{today_str}.xlsx'

        return output.read(), filename

    # ─── Column getters ───────────────────────────────────────────────

    def _get_patient_name(self, submission, order):
        patient = order.patient_id
        return patient.name or ''

    def _get_fecha_prestacion(self, submission, order):
        return order.date_emission

    def _get_dni(self, submission, order):
        return order.patient_id.vat or ''

    def _get_siniestro(self, submission, order):
        return order.siniestro_number or ''

    def _get_cod_prestacion(self, submission, order):
        config = self.art_config_id
        if config and config.service_code:
            return config.service_code
        return order.service_id.code or ''

    def _get_nro_autorizacion(self, submission, order):
        return order.total_sessions or 0

    def _get_primera_sesion(self, submission, order):
        return order.first_session_date

    def _get_ultima_sesion(self, submission, order):
        return order.last_session_date

    def _get_cantidad(self, submission, order):
        return order.done_sessions or 0

    def _get_importe_unitario(self, submission, order):
        return order.unit_price or 0.0

    def _get_total(self, submission, order):
        return (order.unit_price or 0.0) * (order.done_sessions or 0)

    # ─── ZIP generation ───────────────────────────────────────────────

    @staticmethod
    def _ensure_pdf(raw_bytes):
        """Convierte un archivo (PDF, JPEG, PNG, etc.) a PDF en bytes.
        Si ya es PDF lo devuelve tal cual, si es imagen la convierte."""
        if raw_bytes[:4] == b'%PDF':
            return raw_bytes

        # Intentar abrir como imagen (JPEG, PNG, WEBP, TIFF, BMP, etc.)
        try:
            from PIL import Image
            img = Image.open(io.BytesIO(raw_bytes))
            if img.mode in ('RGBA', 'LA', 'PA'):
                img = img.convert('RGB')
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            pdf_buf = io.BytesIO()
            img.save(pdf_buf, format='PDF')
            pdf_buf.seek(0)
            return pdf_buf.read()
        except Exception as e:
            _logger.warning('No se pudo convertir archivo a PDF: %s', e)
            return None

    def _generate_zip(self):
        if not PdfMerger:
            raise UserError(
                'La librería PyPDF2 no está instalada. '
                'Ejecute: pip install PyPDF2'
            )

        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            for submission in self.submission_ids:
                patient_name = submission.patient_id.name or 'Sin_Nombre'
                patient_name = patient_name.replace(' ', '_').replace('/', '-')

                # Recolectar todos los archivos del paciente/orden
                raw_files = []

                # Archivo de la orden médica original (de kinesiology.order)
                if submission.order_id.order_file:
                    raw_files.append(
                        base64.b64decode(submission.order_id.order_file)
                    )

                # Documentos de la presentación
                doc_fields = [
                    'order_scan',
                    'attendance_sheet',
                    'clinical_report',
                    'authorization',
                ]
                for bin_field in doc_fields:
                    data = getattr(submission, bin_field)
                    if data:
                        raw_files.append(base64.b64decode(data))

                if not raw_files:
                    continue

                # Convertir cada archivo a PDF (si es imagen lo convierte)
                pdf_pages = []
                for raw in raw_files:
                    pdf_data = self._ensure_pdf(raw)
                    if pdf_data:
                        pdf_pages.append(io.BytesIO(pdf_data))

                if not pdf_pages:
                    continue

                # Combinar todos los PDFs en uno solo
                merger = PdfMerger()
                for pdf_buf in pdf_pages:
                    try:
                        merger.append(pdf_buf)
                    except Exception as e:
                        _logger.warning(
                            'Error al combinar PDF de %s: %s',
                            patient_name, e,
                        )

                merged_pdf = io.BytesIO()
                merger.write(merged_pdf)
                merger.close()
                merged_pdf.seek(0)

                # Un solo PDF por paciente dentro del ZIP
                zf.writestr(f"{patient_name}.pdf", merged_pdf.read())

        zip_buffer.seek(0)

        prestadora_name = self.prestadora_id.sigla or self.prestadora_id.name or 'Documentacion'
        prestadora_name = prestadora_name.replace(' ', '_').replace('/', '-')
        today_str = fields.Date.today().strftime('%Y-%m')
        filename = f'Documentacion_{prestadora_name}_{today_str}.zip'

        return zip_buffer.read(), filename
