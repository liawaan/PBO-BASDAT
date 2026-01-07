// ============================================
// DASHBOARD JAVASCRIPT - Sistem Parkir
// ============================================

const API_URL = 'http://localhost:5000/api';

// Load dashboard data
async function loadDashboard() {
    try {
        const response = await fetch(`${API_URL}/dashboard`);
        const result = await response.json();

        if (result.status === 'success') {
            const data = result.data;

            // Update capacity stats
            if (data.capacity) {
                document.getElementById('totalSlots').textContent = data.capacity.total_slots;
                document.getElementById('occupiedSlots').textContent = data.capacity.occupied_slots;
                document.getElementById('availableSlots').textContent = data.capacity.available_slots;
            }

            // Update today's revenue
            if (data.daily_stats && data.daily_stats.total_revenue) {
                document.getElementById('todayRevenue').textContent = 
                    'Rp ' + Number(data.daily_stats.total_revenue).toLocaleString('id-ID');
            }

            // Update active sessions
            displayActiveSessions(data.active_sessions);

            // Update logs
            displayLogs(data.recent_logs);
        }
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Display active sessions
function displayActiveSessions(sessions) {
    const container = document.getElementById('activeSessionsContainer');
    
    if (!sessions || sessions.length === 0) {
        container.innerHTML = '<p class="loading">Tidak ada kendaraan parkir saat ini</p>';
        return;
    }

    let html = `
        <table>
            <thead>
                <tr>
                    <th>Pemilik</th>
                    <th>No. Kendaraan</th>
                    <th>Tipe</th>
                    <th>Waktu Masuk</th>
                    <th>Durasi</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
    `;

    sessions.forEach(session => {
        const duration = Math.floor(session.duration_minutes);
        const hours = Math.floor(duration / 60);
        const minutes = duration % 60;
        const durationText = hours > 0 ? `${hours}j ${minutes}m` : `${minutes}m`;

        html += `
            <tr>
                <td>${session.owner_name || '-'}</td>
                <td>${session.vehicle_number || '-'}</td>
                <td>${session.vehicle_type || '-'}</td>
                <td>${formatDateTime(session.entry_time)}</td>
                <td>${durationText}</td>
                <td><span class="status-badge status-active">Aktif</span></td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    container.innerHTML = html;
}

// Display logs
function displayLogs(logs) {
    const container = document.getElementById('logsContainer');
    
    if (!logs || logs.length === 0) {
        container.innerHTML = '<p class="loading">Tidak ada log aktivitas</p>';
        return;
    }

    let html = '';
    logs.slice(0, 10).forEach(log => {
        const icon = log.log_type === 'entry' ? '🚗➡️' : 
                    log.log_type === 'exit' ? '🚗⬅️' : 
                    log.log_type === 'error' ? '⚠️' : 'ℹ️';

        html += `
            <div class="log-item">
                <div class="log-time">${icon} ${formatDateTime(log.created_at)}</div>
                <div class="log-message">${log.message || 'No message'}</div>
            </div>
        `;
    });

    container.innerHTML = html;
}

// Load cards
async function loadCards() {
    try {
        const response = await fetch(`${API_URL}/cards`);
        const result = await response.json();

        if (result.status === 'success') {
            displayCards(result.data);
        }
    } catch (error) {
        console.error('Error loading cards:', error);
    }
}

// Display cards
function displayCards(cards) {
    const container = document.getElementById('cardsContainer');
    
    if (!cards || cards.length === 0) {
        container.innerHTML = '<p class="loading">Tidak ada kartu terdaftar</p>';
        return;
    }

    let html = `
        <table>
            <thead>
                <tr>
                    <th>Card UID</th>
                    <th>Pemilik</th>
                    <th>No. Kendaraan</th>
                    <th>Tipe</th>
                    <th>No. Telepon</th>
                    <th>Saldo</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
    `;

    cards.forEach(card => {
        html += `
            <tr>
                <td><strong>${card.card_uid}</strong></td>
                <td>${card.owner_name || '-'}</td>
                <td>${card.vehicle_number || '-'}</td>
                <td>${card.vehicle_type || '-'}</td>
                <td>${card.phone_number || '-'}</td>
                <td>Rp ${Number(card.balance).toLocaleString('id-ID')}</td>
                <td>
                    <span class="status-badge ${card.is_active ? 'status-active' : 'status-completed'}">
                        ${card.is_active ? 'Aktif' : 'Nonaktif'}
                    </span>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    container.innerHTML = html;
}

// Format date time
function formatDateTime(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleString('id-ID', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Load all data
function loadAllData() {
    loadDashboard();
    loadCards();
}

// Auto refresh every 5 seconds
setInterval(loadAllData, 5000);

// Initial load
loadAllData();
