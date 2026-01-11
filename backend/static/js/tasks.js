// Fonctions partagées pour la gestion des tâches

let currentTaskId = null;

// Charger les statistiques
async function loadStats() {
    try {
        const response = await fetch('/api/v1/tasks/stats');
        const data = await response.json();
        
        const statsHtml = `
            <div class="col-md-3 mb-3">
                <div class="card kpi-card">
                    <div class="card-body">
                        <h5>Total</h5>
                        <h2>${data.total || 0}</h2>
                    </div>
                </div>
            </div>
            <div class="col-md-3 mb-3">
                <div class="card kpi-card success">
                    <div class="card-body">
                        <h5>À faire</h5>
                        <h2>${data.todo || 0}</h2>
                    </div>
                </div>
            </div>
            <div class="col-md-3 mb-3">
                <div class="card kpi-card info">
                    <div class="card-body">
                        <h5>En cours</h5>
                        <h2>${data.in_progress || 0}</h2>
                    </div>
                </div>
            </div>
            <div class="col-md-3 mb-3">
                <div class="card kpi-card success">
                    <div class="card-body">
                        <h5>Terminées</h5>
                        <h2>${data.completed || 0}</h2>
                    </div>
                </div>
            </div>
        `;
        const statsContainer = document.getElementById('taskStats');
        if (statsContainer) {
            statsContainer.innerHTML = statsHtml;
        }
    } catch (error) {
        console.error('Erreur chargement stats:', error);
    }
}

// Afficher les tâches
function displayTasks(tasks) {
    const container = document.getElementById('tasksList');
    if (!container) return;
    
    if (tasks.length === 0) {
        container.innerHTML = '<p class="text-center text-muted">Aucune tâche trouvée</p>';
        return;
    }
    
    container.innerHTML = tasks.map(task => `
        <div class="card mb-3">
            <div class="card-body">
                <div class="d-flex justify-content-between align-items-start">
                    <div class="flex-grow-1">
                        <h5 class="card-title">
                            <span class="badge bg-${getStatusColor(task.status)} me-2">${getStatusLabel(task.status)}</span>
                            ${task.title || 'Sans titre'}
                        </h5>
                        ${task.description ? `<p class="card-text text-muted">${task.description}</p>` : ''}
                        <div class="mt-2">
                            ${task.assignee ? `<small class="text-muted me-3"><i class="bi bi-person"></i> ${task.assignee}</small>` : ''}
                            ${task.due_date ? `<small class="text-muted me-3"><i class="bi bi-calendar"></i> ${formatDate(task.due_date)}</small>` : ''}
                            ${task.completed_at ? `<small class="text-muted me-3"><i class="bi bi-check-circle"></i> Terminée le ${formatDate(task.completed_at)}</small>` : ''}
                            <small class="text-muted me-3"><i class="bi bi-flag"></i> ${getPriorityLabel(task.priority)}</small>
                            ${task.progress !== undefined ? `<small class="text-muted"><i class="bi bi-percent"></i> ${task.progress}%</small>` : ''}
                        </div>
                    </div>
                    <div>
                        <button class="btn btn-sm btn-outline-primary me-1" onclick="editTask('${task._id}')">
                            <i class="bi bi-pencil"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger" onclick="deleteTask('${task._id}')">
                            <i class="bi bi-trash"></i>
                        </button>
                    </div>
                </div>
                ${task.progress !== undefined ? `
                    <div class="progress mt-2" style="height: 8px;">
                        <div class="progress-bar bg-success" role="progressbar" style="width: ${task.progress}%"></div>
                    </div>
                ` : ''}
            </div>
        </div>
    `).join('');
}

function getStatusColor(status) {
    const colors = {
        'todo': 'secondary',
        'in_progress': 'info',
        'completed': 'success',
        'cancelled': 'danger'
    };
    return colors[status] || 'secondary';
}

function getStatusLabel(status) {
    const labels = {
        'todo': 'À faire',
        'in_progress': 'En cours',
        'completed': 'Terminée',
        'cancelled': 'Annulée'
    };
    return labels[status] || status;
}

function getPriorityLabel(priority) {
    const labels = {
        'low': 'Basse',
        'medium': 'Moyenne',
        'high': 'Haute',
        'urgent': 'Urgente'
    };
    return labels[priority] || priority;
}

function formatDate(dateString) {
    if (!dateString) return '';
    return new Date(dateString).toLocaleDateString('fr-FR');
}

function showTaskModal(taskId = null) {
    const modalEl = document.getElementById('taskModal');
    if (!modalEl) return;
    
    currentTaskId = taskId;
    const modal = new bootstrap.Modal(modalEl);
    const form = document.getElementById('taskForm');
    
    if (taskId) {
        const titleEl = document.getElementById('taskModalTitle');
        if (titleEl) titleEl.textContent = 'Modifier la Tâche';
        loadTaskForEdit(taskId);
    } else {
        const titleEl = document.getElementById('taskModalTitle');
        if (titleEl) titleEl.textContent = 'Nouvelle Tâche';
        if (form) form.reset();
        const progressEl = document.getElementById('taskProgress');
        const progressValueEl = document.getElementById('progressValue');
        if (progressEl) progressEl.value = 0;
        if (progressValueEl) progressValueEl.textContent = '0%';
    }
    modal.show();
}

async function loadTaskForEdit(taskId) {
    try {
        const response = await fetch(`/api/v1/tasks/${taskId}`);
        const task = await response.json();
        
        document.getElementById('taskId').value = task._id;
        document.getElementById('taskTitle').value = task.title || '';
        document.getElementById('taskDescription').value = task.description || '';
        document.getElementById('taskStatus').value = task.status || 'todo';
        document.getElementById('taskPriority').value = task.priority || 'medium';
        document.getElementById('taskAssignee').value = task.assignee || '';
        document.getElementById('taskDueDate').value = task.due_date ? task.due_date.split('T')[0] : '';
        const progressEl = document.getElementById('taskProgress');
        const progressValueEl = document.getElementById('progressValue');
        if (progressEl) progressEl.value = task.progress || 0;
        if (progressValueEl) progressValueEl.textContent = (task.progress || 0) + '%';
    } catch (error) {
        console.error('Erreur chargement tâche:', error);
        alert('Erreur lors du chargement de la tâche');
    }
}

async function saveTask() {
    const form = document.getElementById('taskForm');
    if (!form || !form.checkValidity()) {
        if (form) form.reportValidity();
        return;
    }
    
    const taskData = {
        title: document.getElementById('taskTitle').value,
        description: document.getElementById('taskDescription').value,
        status: document.getElementById('taskStatus').value,
        priority: document.getElementById('taskPriority').value,
        assignee: document.getElementById('taskAssignee').value,
        due_date: document.getElementById('taskDueDate').value || null,
        progress: parseInt(document.getElementById('taskProgress').value)
    };
    
    try {
        const taskId = document.getElementById('taskId').value;
        let response;
        
        if (taskId) {
            response = await fetch(`/api/v1/tasks/${taskId}`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(taskData)
            });
        } else {
            response = await fetch('/api/v1/tasks', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(taskData)
            });
        }
        
        if (response.ok) {
            const modalEl = document.getElementById('taskModal');
            if (modalEl) {
                const modal = bootstrap.Modal.getInstance(modalEl);
                if (modal) modal.hide();
            }
            if (typeof loadTasks === 'function') loadTasks();
            loadStats();
            showAlert('Tâche enregistrée avec succès', 'success');
        } else {
            const error = await response.json();
            alert('Erreur: ' + (error.error || 'Erreur inconnue'));
        }
    } catch (error) {
        console.error('Erreur sauvegarde:', error);
        alert('Erreur lors de la sauvegarde');
    }
}

async function editTask(taskId) {
    showTaskModal(taskId);
}

async function deleteTask(taskId) {
    if (!confirm('Êtes-vous sûr de vouloir supprimer cette tâche ?')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/v1/tasks/${taskId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            if (typeof loadTasks === 'function') loadTasks();
            loadStats();
            showAlert('Tâche supprimée avec succès', 'success');
        } else {
            alert('Erreur lors de la suppression');
        }
    } catch (error) {
        console.error('Erreur suppression:', error);
        alert('Erreur lors de la suppression');
    }
}

function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `${message}<button type="button" class="btn-close" data-bs-dismiss="alert"></button>`;
    const container = document.querySelector('.container-fluid');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
    }
}
