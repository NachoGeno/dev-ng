/** @odoo-module **/

import { jsonrpc } from "@web/core/network/rpc_service";

document.addEventListener('DOMContentLoaded', function() {
    if (!document.getElementById('specialty_select')) return;

    let selectedSlot = null;
    let selectedSpecialtyName = '';
    let selectedDoctorName = '';
    let selectedDoctorId = '';
    let selectedDate = '';

    // ─── Paso 1: Selección de especialidad ───
    document.getElementById('specialty_select').addEventListener('change', async function() {
        const specialtyId = this.value;
        if (!specialtyId) return;

        selectedSpecialtyName = this.options[this.selectedIndex].text;
        hideSteps(2, 7);

        const doctors = await jsonrpc('/appointment/doctors', {
            specialty_id: specialtyId
        });

        const doctorSelect = document.getElementById('doctor_select');
        doctorSelect.innerHTML = '<option value="">-- Seleccione un médico --</option>';

        doctors.forEach(doctor => {
            const option = document.createElement('option');
            option.value = doctor.id;
            option.textContent = doctor.name;
            doctorSelect.appendChild(option);
        });

        showStep(2);
    });

    // ─── Paso 2: Selección de médico ───
    document.getElementById('doctor_select').addEventListener('change', async function() {
        if (!this.value) return;

        selectedDoctorId = this.value;
        selectedDoctorName = this.options[this.selectedIndex].text;
        hideSteps(3, 7);

        // Set min date to today
        const today = new Date().toISOString().split('T')[0];
        document.getElementById('date_select').setAttribute('min', today);
        document.getElementById('date_select').value = '';

        // Load available dates for current month
        const now = new Date();
        try {
            const dates = await jsonrpc('/appointment/dates', {
                doctor_id: selectedDoctorId,
                month: now.getMonth() + 1,
                year: now.getFullYear()
            });
            if (dates && dates.length > 0) {
                const hint = document.getElementById('available_dates_hint');
                const datesList = dates.slice(0, 10).map(d => {
                    const parts = d.split('-');
                    return parts[2] + '/' + parts[1];
                }).join(', ');
                document.getElementById('dates_list').textContent = datesList + (dates.length > 10 ? '...' : '');
                hint.classList.remove('d-none');
            }
        } catch(e) {
            // Silently fail - dates hint is optional
        }

        showStep(3);
    });

    // ─── Paso 3: Buscar horarios ───
    document.getElementById('search_btn').addEventListener('click', async function() {
        const date = document.getElementById('date_select').value;
        if (!selectedDoctorId || !date) {
            showMessage('Por favor seleccione una fecha.', 'warning');
            return;
        }

        selectedDate = date;
        hideSteps(4, 7);

        this.disabled = true;
        this.innerHTML = '<i class="fa fa-spinner fa-spin"></i> Buscando...';

        try {
            const slots = await jsonrpc('/appointment/slots', {
                doctor_id: selectedDoctorId,
                date_str: date
            });

            const slotsContainer = document.getElementById('available_slots');
            slotsContainer.innerHTML = '';

            if (!slots || slots.length === 0) {
                document.getElementById('no_slots').classList.remove('d-none');
                showStep(4);
                return;
            }

            document.getElementById('no_slots').classList.add('d-none');

            slots.forEach(slot => {
                const col = document.createElement('div');
                col.className = 'col-md-3 col-sm-4 col-6 mb-3';
                col.innerHTML = `
                    <div class="card appointment-slot" 
                         data-time="${slot.time}" 
                         data-time-display="${slot.time_display}" 
                         data-location="${slot.location || ''}"
                         data-location-id="${slot.location_id || ''}"
                         data-duration="${slot.duration}">
                        <div class="card-body text-center py-3">
                            <h5 class="card-title mb-1">${slot.time_display}</h5>
                            <p class="card-text small text-muted mb-2">${slot.duration} min</p>
                            <p class="card-text small mb-0">${slot.location || ''}</p>
                        </div>
                    </div>
                `;
                slotsContainer.appendChild(col);
            });

            showStep(4);

            // Click en slot → mostrar formulario paciente
            document.querySelectorAll('.appointment-slot').forEach(card => {
                card.addEventListener('click', function() {
                    document.querySelectorAll('.appointment-slot').forEach(c => c.classList.remove('border-primary', 'bg-primary-subtle'));
                    this.classList.add('border-primary', 'bg-primary-subtle');

                    selectedSlot = {
                        time: parseFloat(this.dataset.time),
                        timeDisplay: this.dataset.timeDisplay,
                        location: this.dataset.location,
                        locationId: this.dataset.locationId,
                        duration: this.dataset.duration,
                    };

                    showStep(5);
                });
            });
        } catch (error) {
            showMessage('Error al buscar horarios: ' + error, 'danger');
        } finally {
            this.disabled = false;
            this.innerHTML = '<i class="fa fa-search"></i> Buscar Horarios';
        }
    });

    // ─── Paso 5: Validar datos y mostrar resumen ───
    // Listen for "Continue" from patient form via Enter key or a next button
    document.querySelectorAll('#step5 input').forEach(input => {
        input.addEventListener('keyup', function(e) {
            if (e.key === 'Enter') {
                showSummary();
            }
        });
    });

    // Add a "Continue" button dynamically after the patient form
    const step5 = document.getElementById('step5');
    const continueBtn = document.createElement('button');
    continueBtn.id = 'continue_to_summary';
    continueBtn.className = 'btn btn-primary btn-lg mt-2';
    continueBtn.innerHTML = '<i class="fa fa-arrow-right"></i> Continuar';
    continueBtn.addEventListener('click', showSummary);
    step5.appendChild(continueBtn);

    function showSummary() {
        const name = document.getElementById('patient_name').value.trim();
        const dni = document.getElementById('patient_dni').value.trim();
        const email = document.getElementById('patient_email').value.trim();
        const phone = document.getElementById('patient_phone').value.trim();

        // Basic frontend validation
        if (!name) { showMessage('Ingrese su nombre completo.', 'warning'); return; }
        if (!dni || !/^\d{7,8}$/.test(dni)) { showMessage('El DNI debe contener 7 u 8 dígitos.', 'warning'); return; }
        if (!email || !/^[^@]+@[^@]+\.[^@]+$/.test(email)) { showMessage('Ingrese un email válido.', 'warning'); return; }
        if (!phone || phone.replace(/\D/g, '').length < 10) { showMessage('El teléfono debe tener al menos 10 dígitos.', 'warning'); return; }

        clearMessage();

        // Fill summary
        const dateObj = new Date(selectedDate + 'T12:00:00');
        document.getElementById('confirm_specialty').textContent = selectedSpecialtyName;
        document.getElementById('confirm_doctor').textContent = selectedDoctorName;
        document.getElementById('confirm_date').textContent = dateObj.toLocaleDateString('es-AR');
        document.getElementById('confirm_time').textContent = selectedSlot.timeDisplay;
        document.getElementById('confirm_location').textContent = selectedSlot.location || 'Sin especificar';
        document.getElementById('confirm_patient').textContent = name;
        document.getElementById('confirm_dni').textContent = dni;
        document.getElementById('confirm_email').textContent = email;
        document.getElementById('confirm_phone').textContent = phone;

        showStep(6);
    }

    // ─── Paso 6: Confirmar reserva ───
    document.getElementById('confirm_btn').addEventListener('click', async function() {
        if (!selectedSlot) return;

        this.disabled = true;
        this.innerHTML = '<i class="fa fa-spinner fa-spin"></i> Reservando...';

        try {
            const result = await jsonrpc('/appointment/reserve', {
                doctor_id: selectedDoctorId,
                date_str: selectedDate,
                time_float: selectedSlot.time,
                patient_name: document.getElementById('patient_name').value.trim(),
                patient_dni: document.getElementById('patient_dni').value.trim(),
                patient_email: document.getElementById('patient_email').value.trim(),
                patient_phone: document.getElementById('patient_phone').value.trim(),
                notes: document.getElementById('patient_notes').value.trim(),
            });

            if (result.success) {
                hideSteps(1, 6);
                document.getElementById('success_message').textContent = result.message;
                document.getElementById('success_turno_number').textContent = result.appointment_name || '';
                showStep(7);
            } else {
                showMessage(result.error || 'Error al reservar el turno.', 'danger');
                this.disabled = false;
                this.innerHTML = '<i class="fa fa-check"></i> Confirmar Reserva';
            }
        } catch (error) {
            showMessage('Error al reservar el turno.', 'danger');
            this.disabled = false;
            this.innerHTML = '<i class="fa fa-check"></i> Confirmar Reserva';
        }
    });

    // ─── Botón volver ───
    document.getElementById('back_btn').addEventListener('click', function() {
        hideSteps(6, 6);
    });

    // ─── Helpers ───
    function showStep(n) {
        const el = document.getElementById('step' + n);
        if (el) el.classList.remove('d-none');
    }

    function hideSteps(from, to) {
        for (let i = from; i <= to; i++) {
            const el = document.getElementById('step' + i);
            if (el) el.classList.add('d-none');
        }
    }

    function showMessage(message, type) {
        const messageArea = document.getElementById('message_area');
        messageArea.innerHTML = `
            <div class="alert alert-${type} alert-dismissible fade show" role="alert">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
    }

    function clearMessage() {
        document.getElementById('message_area').innerHTML = '';
    }
});
