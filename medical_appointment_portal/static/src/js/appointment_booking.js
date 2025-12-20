/** @odoo-module **/

import { jsonrpc } from "@web/core/network/rpc_service";

document.addEventListener('DOMContentLoaded', function() {
    if (!document.getElementById('specialty_select')) return;

    let selectedAppointment = null;
    let selectedSpecialtyName = '';
    let selectedDoctorName = '';

    // Paso 1: Selección de especialidad
    document.getElementById('specialty_select').addEventListener('change', async function() {
        const specialtyId = this.value;
        if (!specialtyId) return;

        selectedSpecialtyName = this.options[this.selectedIndex].text;

        // Cargar médicos de la especialidad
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

        // Mostrar paso 2
        document.getElementById('step2').classList.remove('d-none');
    });

    // Paso 2: Selección de médico
    document.getElementById('doctor_select').addEventListener('change', function() {
        if (this.value) {
            selectedDoctorName = this.options[this.selectedIndex].text;
            document.getElementById('step3').classList.remove('d-none');
        }
    });

    // Paso 3: Buscar turnos
    document.getElementById('search_btn').addEventListener('click', async function() {
        const specialtyId = document.getElementById('specialty_select').value;
        const doctorId = document.getElementById('doctor_select').value;
        const date = document.getElementById('date_select').value;

        if (!specialtyId || !doctorId || !date) {
            showMessage('Por favor complete todos los campos', 'warning');
            return;
        }

        // Buscar turnos disponibles
        const appointments = await jsonrpc('/appointment/search', {
            specialty_id: specialtyId,
            doctor_id: doctorId,
            date_from: date,
            date_to: date
        });

        const slotsContainer = document.getElementById('available_slots');
        slotsContainer.innerHTML = '';

        if (appointments.length === 0) {
            document.getElementById('no_slots').classList.remove('d-none');
            document.getElementById('step4').classList.remove('d-none');
            return;
        }

        document.getElementById('no_slots').classList.add('d-none');

        appointments.forEach(apt => {
            const col = document.createElement('div');
            col.className = 'col-md-3 col-sm-6 mb-3';
            col.innerHTML = `
                <div class="card appointment-slot" data-id="${apt.id}" data-time="${apt.time_display}" data-location="${apt.location}">
                    <div class="card-body text-center">
                        <h5 class="card-title">${apt.time_display}</h5>
                        <p class="card-text small">${apt.location || 'Sin especificar'}</p>
                        <button class="btn btn-primary btn-sm select-slot">Seleccionar</button>
                    </div>
                </div>
            `;
            slotsContainer.appendChild(col);
        });

        document.getElementById('step4').classList.remove('d-none');

        // Event listeners para seleccionar turno
        document.querySelectorAll('.select-slot').forEach(btn => {
            btn.addEventListener('click', function() {
                const card = this.closest('.appointment-slot');
                selectedAppointment = {
                    id: card.dataset.id,
                    time: card.dataset.time,
                    location: card.dataset.location
                };

                // Llenar resumen
                document.getElementById('confirm_specialty').textContent = selectedSpecialtyName;
                document.getElementById('confirm_doctor').textContent = selectedDoctorName;
                document.getElementById('confirm_date').textContent = new Date(date).toLocaleDateString('es-AR');
                document.getElementById('confirm_time').textContent = selectedAppointment.time;
                document.getElementById('confirm_location').textContent = selectedAppointment.location || 'Sin especificar';

                document.getElementById('step5').classList.remove('d-none');
            });
        });
    });

    // Paso 5: Confirmar reserva
    document.getElementById('confirm_btn').addEventListener('click', async function() {
        if (!selectedAppointment) return;

        this.disabled = true;
        this.innerHTML = '<i class="fa fa-spinner fa-spin"></i> Reservando...';

        try {
            const result = await jsonrpc('/appointment/reserve', {
                appointment_id: selectedAppointment.id
            });

            if (result.success) {
                showMessage(result.message, 'success');
                setTimeout(() => {
                    window.location.href = '/my/turnos';
                }, 2000);
            } else {
                showMessage(result.error || 'Error al reservar el turno', 'danger');
                this.disabled = false;
                this.innerHTML = '<i class="fa fa-check"></i> Confirmar Reserva';
            }
        } catch (error) {
            showMessage('Error al reservar el turno: ' + error, 'danger');
            this.disabled = false;
            this.innerHTML = '<i class="fa fa-check"></i> Confirmar Reserva';
        }
    });

    // Botón volver
    document.getElementById('back_btn').addEventListener('click', function() {
        document.getElementById('step5').classList.add('d-none');
        selectedAppointment = null;
    });

    function showMessage(message, type) {
        const messageArea = document.getElementById('message_area');
        messageArea.innerHTML = `
            <div class="alert alert-${type} alert-dismissible fade show" role="alert">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
    }
});
