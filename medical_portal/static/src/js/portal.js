/** 
 * Medical Portal - JavaScript
 * Funciones para mejorar la UX del portal médico
 */

odoo.define('medical_portal.portal', function (require) {
    'use strict';

    var publicWidget = require('web.public.widget');
    var ajax = require('web.ajax');
    var core = require('web.core');
    var _t = core._t;

    // Widget para el formulario público de estudios
    publicWidget.registry.MedicalPortalPublicStudies = publicWidget.Widget.extend({
        selector: '.medical_form',
        events: {
            'input #dni': '_onDniInput',
            'blur #code': '_onCodeBlur',
            'submit': '_onFormSubmit',
        },

        start: function () {
            this._super.apply(this, arguments);
            this._initializeForm();
        },

        _initializeForm: function () {
            // Auto-focus en el primer campo
            this.$('#dni').focus();
            
            // Agregar indicadores de ayuda
            this._addHelpTooltips();
            
            // Configurar validación en tiempo real
            this._setupRealtimeValidation();
        },

        _onDniInput: function (ev) {
            var $input = $(ev.currentTarget);
            var value = $input.val();
            
            // Solo permitir números
            value = value.replace(/[^0-9]/g, '');
            $input.val(value);
            
            // Validar longitud
            if (value.length > 0 && value.length < 7) {
                this._showFieldError($input, 'El DNI debe tener al menos 7 dígitos');
            } else if (value.length > 8) {
                $input.val(value.substring(0, 8));
                this._showFieldError($input, 'El DNI no puede tener más de 8 dígitos');
            } else if (value.length >= 7) {
                this._clearFieldError($input);
            }
        },

        _onCodeBlur: function (ev) {
            var self = this;
            var $input = $(ev.currentTarget);
            var code = $input.val().trim();
            
            if (!code) {
                return;
            }
            
            // Mostrar loading
            var $feedback = $('#code-validation-feedback');
            $feedback.html('<div class="medical-loading"></div> Validando código...');
            
            // Validar código via AJAX
            ajax.jsonRpc('/my/studies/validate-code', 'call', {
                code: code
            }).then(function (result) {
                if (result.valid) {
                    $feedback.html(
                        '<div class="medical-success-state">' +
                        '<i class="fa fa-check-circle"></i> ' + result.message +
                        '</div>'
                    );
                    self._clearFieldError($input);
                } else {
                    $feedback.html(
                        '<div class="medical-error-state">' +
                        '<i class="fa fa-exclamation-circle"></i> ' + result.message +
                        '</div>'
                    );
                    self._showFieldError($input, result.message);
                }
            }).catch(function () {
                $feedback.html(
                    '<div class="medical-error-state">' +
                    '<i class="fa fa-exclamation-triangle"></i> Error al validar el código' +
                    '</div>'
                );
            });
        },

        _onFormSubmit: function (ev) {
            var self = this;
            var $form = $(ev.currentTarget);
            var dni = $('#dni').val();
            var code = $('#code').val();
            
            // Validaciones finales
            if (!dni || dni.length < 7) {
                ev.preventDefault();
                this._showFieldError($('#dni'), 'Por favor ingrese un DNI válido');
                $('#dni').focus();
                return false;
            }
            
            if (!code) {
                ev.preventDefault();
                this._showFieldError($('#code'), 'Por favor ingrese el código de estudio');
                $('#code').focus();
                return false;
            }
            
            // Deshabilitar botón y mostrar loading
            var $submitBtn = $form.find('button[type="submit"]');
            $submitBtn.prop('disabled', true);
            $submitBtn.html('<i class="fa fa-spinner fa-spin"></i> Procesando...');
        },

        _showFieldError: function ($field, message) {
            $field.addClass('is-invalid');
            var $error = $field.next('.invalid-feedback');
            if (!$error.length) {
                $error = $('<div class="invalid-feedback"></div>');
                $field.after($error);
            }
            $error.text(message);
        },

        _clearFieldError: function ($field) {
            $field.removeClass('is-invalid');
            $field.next('.invalid-feedback').remove();
        },

        _addHelpTooltips: function () {
            // Agregar tooltips de ayuda
            $('#dni').attr('title', 'Ingrese su DNI sin puntos ni espacios');
            $('#code').attr('title', 'Código proporcionado por el centro médico');
            
            // Activar tooltips de Bootstrap
            $('[title]').tooltip({
                placement: 'top',
                trigger: 'focus'
            });
        },

        _setupRealtimeValidation: function () {
            // Configurar validación en tiempo real para todos los campos
            this.$('input[required]').on('blur', function () {
                var $this = $(this);
                if (!$this.val()) {
                    $this.addClass('is-invalid');
                } else {
                    $this.removeClass('is-invalid');
                }
            });
        }
    });

    // Widget para el dashboard del paciente
    publicWidget.registry.MedicalPortalPatientDashboard = publicWidget.Widget.extend({
        selector: '.patient-dashboard',
        events: {
            'click .quick-access-studies': '_onQuickAccessStudies',
            'click .authorize-doctor-quick': '_onAuthorizeDoctorQuick',
        },

        start: function () {
            this._super.apply(this, arguments);
            this._loadDashboardStats();
            this._setupCharts();
        },

        _onQuickAccessStudies: function (ev) {
            ev.preventDefault();
            var $btn = $(ev.currentTarget);
            
            // Mostrar loading
            $btn.html('<i class="fa fa-spinner fa-spin"></i> Generando acceso...');
            $btn.prop('disabled', true);
            
            ajax.jsonRpc('/my/patient/quick-access', 'call', {}).then(function (result) {
                if (result.success) {
                    // Abrir en nueva pestaña
                    window.open(result.url, '_blank');
                    
                    // Mostrar mensaje de éxito
                    $btn.html('<i class="fa fa-check"></i> Acceso generado');
                    setTimeout(function () {
                        $btn.html('<i class="fa fa-file-medical"></i> Ver Estudios');
                        $btn.prop('disabled', false);
                    }, 3000);
                } else {
                    // Mostrar error
                    $btn.html('<i class="fa fa-exclamation-triangle"></i> Error');
                    alert(result.error || 'Error al generar acceso');
                    $btn.prop('disabled', false);
                }
            });
        },

        _onAuthorizeDoctorQuick: function (ev) {
            ev.preventDefault();
            var self = this;
            
            // Mostrar modal de búsqueda de médicos
            this._showDoctorSearchModal();
        },

        _loadDashboardStats: function () {
            // Cargar estadísticas del dashboard via AJAX si es necesario
            var $statsContainer = $('.patient-stats');
            if ($statsContainer.length) {
                // Animación de números
                $('.patient-stat-number').each(function () {
                    var $this = $(this);
                    var value = parseInt($this.text());
                    $this.text('0');
                    
                    $({count: 0}).animate({count: value}, {
                        duration: 1000,
                        easing: 'swing',
                        step: function () {
                            $this.text(Math.ceil(this.count));
                        }
                    });
                });
            }
        },

        _setupCharts: function () {
            // Configurar gráficos si hay elementos canvas
            var $chartCanvas = $('#patient-access-chart');
            if ($chartCanvas.length && window.Chart) {
                // Implementar gráfico de accesos
                this._createAccessChart($chartCanvas);
            }
        },

        _showDoctorSearchModal: function () {
            // Crear y mostrar modal de búsqueda
            var modalHtml = `
                <div class="modal fade" id="doctorSearchModal" tabindex="-1">
                    <div class="modal-dialog modal-lg">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h5 class="modal-title">Buscar y Autorizar Médico</h5>
                                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                            </div>
                            <div class="modal-body">
                                <input type="text" class="form-control form-control-lg mb-3" 
                                       id="doctorSearchInput" 
                                       placeholder="Escriba el nombre del médico...">
                                <div id="doctorSearchResults"></div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            $('body').append(modalHtml);
            var $modal = $('#doctorSearchModal');
            $modal.modal('show');
            
            // Configurar búsqueda
            $('#doctorSearchInput').on('keyup', _.debounce(this._searchDoctors.bind(this), 300));
            
            // Limpiar al cerrar
            $modal.on('hidden.bs.modal', function () {
                $(this).remove();
            });
        },

        _searchDoctors: function () {
            var query = $('#doctorSearchInput').val();
            var $results = $('#doctorSearchResults');
            
            if (query.length < 2) {
                $results.html('<p class="text-muted">Ingrese al menos 2 caracteres para buscar</p>');
                return;
            }
            
            $results.html('<div class="text-center"><i class="fa fa-spinner fa-spin"></i> Buscando...</div>');
            
            ajax.jsonRpc('/my/patient/doctor-search', 'call', {
                query: query
            }).then(function (result) {
                if (result.success && result.doctors.length > 0) {
                    var html = '<div class="list-group">';
                    result.doctors.forEach(function (doctor) {
                        html += `
                            <div class="list-group-item">
                                <div class="d-flex justify-content-between align-items-center">
                                    <div>
                                        <h6 class="mb-0">${doctor.name}</h6>
                                        <small class="text-muted">${doctor.email || 'Sin email'}</small>
                                    </div>
                                    <button class="btn btn-success btn-sm authorize-doctor" 
                                            data-doctor-id="${doctor.id}">
                                        <i class="fa fa-check"></i> Autorizar
                                    </button>
                                </div>
                            </div>
                        `;
                    });
                    html += '</div>';
                    $results.html(html);
                    
                    // Configurar botones de autorización
                    $('.authorize-doctor').on('click', function () {
                        var doctorId = $(this).data('doctor-id');
                        window.location.href = '/my/patient/authorize-doctor?doctor_id=' + doctorId;
                    });
                } else {
                    $results.html('<p class="text-muted text-center">No se encontraron médicos</p>');
                }
            });
        }
    });

    // Widget para el dashboard del médico
    publicWidget.registry.MedicalPortalDoctorDashboard = publicWidget.Widget.extend({
        selector: '.doctor-dashboard',
        events: {
            'click .load-statistics': '_onLoadStatistics',
            'change #stats-period': '_onStatsPeriodChange',
        },

        start: function () {
            this._super.apply(this, arguments);
            this._initializeStats();
        },

        _initializeStats: function () {
            // Cargar estadísticas iniciales
            this._loadStatistics('month');
            
            // Configurar actualización automática cada 5 minutos
            setInterval(function () {
                this._loadStatistics('month');
            }.bind(this), 300000);
        },

        _onLoadStatistics: function (ev) {
            ev.preventDefault();
            this._loadStatistics('month');
        },

        _onStatsPeriodChange: function (ev) {
            var period = $(ev.currentTarget).val();
            this._loadStatistics(period);
        },

        _loadStatistics: function (period) {
            var self = this;
            var $container = $('.doctor-statistics');
            
            if (!$container.length) {
                return;
            }
            
            // Mostrar loading
            $container.html('<div class="text-center p-4"><i class="fa fa-spinner fa-spin fa-2x"></i></div>');
            
            ajax.jsonRpc('/my/doctor/statistics', 'call', {
                period: period
            }).then(function (result) {
                if (result.success) {
                    self._renderStatistics(result.statistics, period);
                } else {
                    $container.html('<div class="alert alert-danger">Error al cargar estadísticas</div>');
                }
            });
        },

        _renderStatistics: function (stats, period) {
            // Renderizar estadísticas en formato visual
            var html = '<div class="row">';
            
            Object.keys(stats).forEach(function (key) {
                var stat = stats[key];
                html += `
                    <div class="col-md-6 mb-3">
                        <div class="card text-center">
                            <div class="card-body">
                                <h5>${key}</h5>
                                <h3 class="text-primary">${stat.accesses}</h3>
                                <small class="text-muted">Pacientes únicos: ${stat.unique_patients}</small>
                            </div>
                        </div>
                    </div>
                `;
            });
            
            html += '</div>';
            $('.doctor-statistics').html(html);
        }
    });

    // Función global para mejorar accesibilidad
    $(document).ready(function () {
        // Aumentar tamaño de fuente con teclas de acceso rápido
        var fontSize = 100;
        
        $(document).on('keydown', function (e) {
            // Ctrl + Plus: Aumentar fuente
            if (e.ctrlKey && (e.keyCode === 107 || e.keyCode === 187)) {
                e.preventDefault();
                fontSize += 10;
                $('body').css('font-size', fontSize + '%');
            }
            // Ctrl + Minus: Disminuir fuente
            else if (e.ctrlKey && (e.keyCode === 109 || e.keyCode === 189)) {
                e.preventDefault();
                fontSize -= 10;
                $('body').css('font-size', fontSize + '%');
            }
            // Ctrl + 0: Restablecer fuente
            else if (e.ctrlKey && e.keyCode === 48) {
                e.preventDefault();
                fontSize = 100;
                $('body').css('font-size', fontSize + '%');
            }
        });
        
        // Alto contraste toggle
        $('#toggle-high-contrast').on('click', function () {
            $('body').toggleClass('medical-high-contrast');
        });
        
        // Focus visible para navegación por teclado
        $('a, button, input, select, textarea').addClass('medical-focus-visible');
        
        // Mensajes de confirmación mejorados
        $('[data-confirm]').on('click', function (e) {
            var message = $(this).data('confirm');
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
        
        // Auto-save en formularios
        var autoSaveTimer;
        $('form.auto-save').on('input', 'input, textarea', function () {
            clearTimeout(autoSaveTimer);
            var $form = $(this).closest('form');
            
            autoSaveTimer = setTimeout(function () {
                // Guardar en localStorage
                var formData = $form.serialize();
                localStorage.setItem('medical_form_' + $form.attr('id'), formData);
                
                // Mostrar indicador
                $form.find('.auto-save-indicator').html(
                    '<i class="fa fa-check text-success"></i> Guardado automáticamente'
                );
            }, 2000);
        });
        
        // Restaurar datos de auto-save
        $('form.auto-save').each(function () {
            var $form = $(this);
            var savedData = localStorage.getItem('medical_form_' + $form.attr('id'));
            
            if (savedData) {
                // Preguntar si restaurar
                if (confirm('Se encontraron datos guardados. ¿Desea restaurarlos?')) {
                    // Restaurar datos
                    var params = new URLSearchParams(savedData);
                    params.forEach(function (value, key) {
                        $form.find('[name="' + key + '"]').val(value);
                    });
                }
            }
        });
        
        // Print friendly
        $('.btn-print').on('click', function () {
            window.print();
        });
    });
    
    return {
        MedicalPortalPublicStudies: publicWidget.registry.MedicalPortalPublicStudies,
        MedicalPortalPatientDashboard: publicWidget.registry.MedicalPortalPatientDashboard,
        MedicalPortalDoctorDashboard: publicWidget.registry.MedicalPortalDoctorDashboard,
    };
});
