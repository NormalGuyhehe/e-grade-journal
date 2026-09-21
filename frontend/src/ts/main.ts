import { api } from './api';
import type { Student, Subject, Grade, ReportResponse } from './types';

declare const Chart: any;

// === STATE ===
let currentTab = 'dashboard';
let theme = localStorage.getItem('theme') || 'light';
let charts: any[] = [];

// === HELPERS ===
function esc(s: string): string {
    if (!s) return '';
    const d = document.createElement('div');
    d.textContent = s;
    return d.innerHTML;
}

function destroyCharts() {
    charts.forEach(c => c.destroy());
    charts = [];
}

// === THEME ===
function initTheme() {
    document.documentElement.setAttribute('data-theme', theme);
    updateThemeIcon();
}

function toggleTheme() {
    theme = theme === 'light' ? 'dark' : 'light';
    localStorage.setItem('theme', theme);
    document.documentElement.setAttribute('data-theme', theme);
    updateThemeIcon();
}

function updateThemeIcon() {
    const btn = document.getElementById('themeToggle');
    if (btn) btn.textContent = theme === 'light' ? '🌙' : '☀️';
}

// === TOASTS ===
function showToast(message: string, type: 'success' | 'error' = 'success') {
    const container = document.getElementById('toastContainer')!;
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    const icon = type === 'success' ? '✅' : '❌';
    toast.innerHTML = `
        <span class="toast-icon">${icon}</span>
        <span class="toast-message">${esc(message)}</span>
    `;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100px)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// === MODAL ===
function showModal(title: string, content: string, onSave: () => Promise<void>) {
    closeModal();
    
    const container = document.getElementById('modalContainer')!;
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
        <div class="modal">
            <div class="modal-header">
                <h2 class="modal-title">${esc(title)}</h2>
                <button class="modal-close" id="modalClose">×</button>
            </div>
            <div class="modal-body">${content}</div>
            <div style="margin-top: 1.5rem; display: flex; gap: 0.75rem; justify-content: flex-end;">
                <button class="btn btn-secondary" id="modalCancel">Отмена</button>
                <button class="btn btn-primary" id="modalSave">Сохранить</button>
            </div>
        </div>
    `;
    container.appendChild(overlay);

    overlay.querySelector('#modalClose')!.addEventListener('click', closeModal);
    overlay.querySelector('#modalCancel')!.addEventListener('click', closeModal);
    overlay.addEventListener('click', (e) => {
        if (e.target === overlay) closeModal();
    });
    overlay.querySelector('#modalSave')!.addEventListener('click', async () => {
        try {
            await onSave();
            closeModal();
        } catch (err: any) {
            showToast(err.message || 'Ошибка сохранения', 'error');
        }
    });
}

function closeModal() {
    const container = document.getElementById('modalContainer')!;
    container.innerHTML = '';
}

// === NAVIGATION ===
function setupNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            const tab = item.getAttribute('data-tab');
            if (tab) switchTab(tab);
        });
    });

    document.getElementById('menuToggle')?.addEventListener('click', () => {
        document.getElementById('sidebar')?.classList.toggle('open');
    });

    document.getElementById('themeToggle')?.addEventListener('click', toggleTheme);
}

function switchTab(tab: string) {
    currentTab = tab;

    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.toggle('active', item.getAttribute('data-tab') === tab);
    });

    const titles: Record<string, string> = {
        dashboard: 'Дашборд',
        students: 'Студенты',
        subjects: 'Дисциплины',
        grades: 'Оценки',
        reports: 'Отчёты'
    };

    const pageTitle = document.getElementById('pageTitle');
    if (pageTitle) pageTitle.textContent = titles[tab] || 'ЭЖО';

    document.getElementById('sidebar')?.classList.remove('open');
    render();
}

// === MAIN RENDER ===
async function render() {
    const content = document.getElementById('content')!;
    content.classList.add('loading');
    destroyCharts();

    try {
        switch (currentTab) {
            case 'dashboard': await renderDashboard(content); break;
            case 'students': await renderStudents(content); break;
            case 'subjects': await renderSubjects(content); break;
            case 'grades': await renderGrades(content); break;
            case 'reports': await renderReports(content); break;
        }
    } catch (error) {
        console.error(error);
        showToast('Ошибка загрузки данных', 'error');
    } finally {
        content.classList.remove('loading');
    }
}

// === DASHBOARD ===
async function renderDashboard(content: HTMLElement) {
    const [students, subjects, grades] = await Promise.all([
        api.get_students(),
        api.get_subjects(),
        api.get_grades()
    ]);

    const avgScore = grades.length > 0
        ? (grades.reduce((sum, g) => sum + g.score, 0) / grades.length).toFixed(1)
        : '0.0';

    content.innerHTML = `
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon">👨‍🎓</div>
                </div>
                <div class="stat-value">${students.length}</div>
                <div class="stat-label">Студентов</div>
            </div>
            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon">📖</div>
                </div>
                <div class="stat-value">${subjects.length}</div>
                <div class="stat-label">Дисциплин</div>
            </div>
            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon">✏️</div>
                </div>
                <div class="stat-value">${grades.length}</div>
                <div class="stat-label">Оценок</div>
            </div>
            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon">📊</div>
                </div>
                <div class="stat-value">${avgScore}</div>
                <div class="stat-label">Средний балл</div>
            </div>
        </div>

        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Динамика оценок</h3>
            </div>
            <div class="chart-container">
                <canvas id="gradesChart"></canvas>
            </div>
        </div>

        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Последние оценки</h3>
            </div>
            ${grades.length === 0 ? `
                <div class="empty-state">
                    <div class="empty-state-icon">📭</div>
                    <div class="empty-state-text">Пока нет оценок</div>
                </div>
            ` : `
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Студент</th>
                                <th>Дисциплина</th>
                                <th>Балл</th>
                                <th>Дата</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${grades.slice(-10).reverse().map(g => `
                                <tr>
                                    <td>${esc(g.student_name || '')}</td>
                                    <td>${esc(g.subject_title || '')}</td>
                                    <td><span class="badge ${g.score >= 60 ? 'badge-success' : 'badge-danger'}">${g.score}</span></td>
                                    <td>${g.assigned_date}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `}
        </div>
    `;

    // График динамики
    const canvas = document.getElementById('gradesChart') as HTMLCanvasElement;
    if (canvas && grades.length > 0) {
        const byDate: Record<string, number[]> = {};
        grades.forEach(g => {
            if (!byDate[g.assigned_date]) byDate[g.assigned_date] = [];
            byDate[g.assigned_date].push(g.score);
        });

        const labels = Object.keys(byDate).sort();
        const averages = labels.map(d => {
            const arr = byDate[d];
            return arr.reduce((a, b) => a + b, 0) / arr.length;
        });

        const textColor = theme === 'dark' ? '#f1f5f9' : '#0f172a';
        const gridColor = theme === 'dark' ? 'rgba(148,163,184,0.1)' : 'rgba(148,163,184,0.2)';

        const chart = new Chart(canvas, {
            type: 'line',
            data: {
                labels,
                datasets: [{
                    label: 'Средний балл',
                    data: averages,
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: '#10b981',
                    pointRadius: 5,
                    pointHoverRadius: 7
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: { color: textColor },
                        grid: { color: gridColor }
                    },
                    x: {
                        ticks: { color: textColor },
                        grid: { color: gridColor }
                    }
                }
            }
        });
        charts.push(chart);
    }
}

// === STUDENTS ===
async function renderStudents(content: HTMLElement) {
    const students = await api.get_students();

    content.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Список студентов (${students.length})</h3>
                <button class="btn btn-primary" id="addStudentBtn">+ Добавить</button>
            </div>
            ${students.length === 0 ? `
                <div class="empty-state">
                    <div class="empty-state-icon">👨‍🎓</div>
                    <div class="empty-state-text">Нет студентов. Добавьте первого!</div>
                </div>
            ` : `
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>ФИО</th>
                                <th>Группа</th>
                                <th>Действия</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${students.map(s => `
                                <tr>
                                    <td>${s.id}</td>
                                    <td>${esc(s.full_name)}</td>
                                    <td><span class="badge badge-success">${esc(s.group_name)}</span></td>
                                    <td>
                                        <button class="btn btn-icon btn-secondary" data-edit="${s.id}" title="Редактировать">✏️</button>
                                        <button class="btn btn-icon btn-danger" data-delete="${s.id}" title="Удалить">🗑️</button>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `}
        </div>
    `;

    document.getElementById('addStudentBtn')?.addEventListener('click', () => showStudentModal());

    content.querySelectorAll('[data-edit]').forEach(btn => {
        btn.addEventListener('click', () => {
            const id = Number(btn.getAttribute('data-edit'));
            const student = students.find(s => s.id === id);
            if (student) showStudentModal(student);
        });
    });

    content.querySelectorAll('[data-delete]').forEach(btn => {
        btn.addEventListener('click', async () => {
            const id = Number(btn.getAttribute('data-delete'));
            if (confirm('Удалить студента и все его оценки?')) {
                try {
                    await api.delete_student(id);
                    showToast('Студент удалён', 'success');
                    render();
                } catch (e: any) {
                    showToast(e.message || 'Ошибка удаления', 'error');
                }
            }
        });
    });
}

function showStudentModal(student?: Student) {
    const isEdit = !!student;
    const form = `
        <div class="form-group">
            <label class="form-label">ФИО</label>
            <input type="text" class="form-input" id="f_full_name" value="${esc(student?.full_name || '')}" placeholder="Иванов Иван Иванович" required>
        </div>
        <div class="form-group">
            <label class="form-label">Группа</label>
            <input type="text" class="form-input" id="f_group_name" value="${esc(student?.group_name || '')}" placeholder="ИТ-21" required>
        </div>
    `;

    showModal(isEdit ? 'Редактировать студента' : 'Добавить студента', form, async () => {
        const full_name = (document.getElementById('f_full_name') as HTMLInputElement).value.trim();
        const group_name = (document.getElementById('f_group_name') as HTMLInputElement).value.trim();

        if (!full_name || !group_name) throw new Error('Заполните все поля');

        if (isEdit && student) {
            await api.update_student(student.id, { full_name, group_name });
            showToast('Студент обновлён', 'success');
        } else {
            await api.create_student({ full_name, group_name });
            showToast('Студент добавлен', 'success');
        }
        render();
    });
}

// === SUBJECTS ===
async function renderSubjects(content: HTMLElement) {
    const subjects = await api.get_subjects();

    content.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Дисциплины (${subjects.length})</h3>
                <button class="btn btn-primary" id="addSubjectBtn">+ Добавить</button>
            </div>
            ${subjects.length === 0 ? `
                <div class="empty-state">
                    <div class="empty-state-icon">📖</div>
                    <div class="empty-state-text">Нет дисциплин. Добавьте первую!</div>
                </div>
            ` : `
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Название</th>
                                <th>Действия</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${subjects.map(s => `
                                <tr>
                                    <td>${s.id}</td>
                                    <td>${esc(s.title)}</td>
                                    <td>
                                        <button class="btn btn-icon btn-secondary" data-edit="${s.id}" title="Редактировать">✏️</button>
                                        <button class="btn btn-icon btn-danger" data-delete="${s.id}" title="Удалить">🗑️</button>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `}
        </div>
    `;

    document.getElementById('addSubjectBtn')?.addEventListener('click', () => showSubjectModal());

    content.querySelectorAll('[data-edit]').forEach(btn => {
        btn.addEventListener('click', () => {
            const id = Number(btn.getAttribute('data-edit'));
            const subject = subjects.find(s => s.id === id);
            if (subject) showSubjectModal(subject);
        });
    });

    content.querySelectorAll('[data-delete]').forEach(btn => {
        btn.addEventListener('click', async () => {
            const id = Number(btn.getAttribute('data-delete'));
            if (confirm('Удалить дисциплину и все оценки по ней?')) {
                try {
                    await api.delete_subject(id);
                    showToast('Дисциплина удалена', 'success');
                    render();
                } catch (e: any) {
                    showToast(e.message || 'Ошибка удаления', 'error');
                }
            }
        });
    });
}

function showSubjectModal(subject?: Subject) {
    const isEdit = !!subject;
    const form = `
        <div class="form-group">
            <label class="form-label">Название дисциплины</label>
            <input type="text" class="form-input" id="f_title" value="${esc(subject?.title || '')}" placeholder="Математический анализ" required>
        </div>
    `;

    showModal(isEdit ? 'Редактировать дисциплину' : 'Добавить дисциплину', form, async () => {
        const title = (document.getElementById('f_title') as HTMLInputElement).value.trim();
        if (!title) throw new Error('Заполните название');

        if (isEdit && subject) {
            await api.update_subject(subject.id, { title });
            showToast('Дисциплина обновлена', 'success');
        } else {
            await api.create_subject({ title });
            showToast('Дисциплина добавлена', 'success');
        }
        render();
    });
}

// === GRADES ===
async function renderGrades(content: HTMLElement) {
    const [grades, students, subjects] = await Promise.all([
        api.get_grades(),
        api.get_students(),
        api.get_subjects()
    ]);

    content.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Журнал оценок (${grades.length})</h3>
                <button class="btn btn-primary" id="addGradeBtn">+ Поставить оценку</button>
            </div>
            ${grades.length === 0 ? `
                <div class="empty-state">
                    <div class="empty-state-icon">✏️</div>
                    <div class="empty-state-text">Нет оценок. Поставьте первую!</div>
                </div>
            ` : `
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Студент</th>
                                <th>Дисциплина</th>
                                <th>Балл</th>
                                <th>Дата</th>
                                <th>Действия</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${grades.map(g => `
                                <tr>
                                    <td>${esc(g.student_name || '')}</td>
                                    <td>${esc(g.subject_title || '')}</td>
                                    <td><span class="badge ${g.score >= 60 ? 'badge-success' : 'badge-danger'}">${g.score}</span></td>
                                    <td>${g.assigned_date}</td>
                                    <td>
                                        <button class="btn btn-icon btn-danger" data-delete="${g.id}" title="Удалить">🗑️</button>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `}
        </div>
    `;

    document.getElementById('addGradeBtn')?.addEventListener('click', () => showGradeModal(students, subjects));

    content.querySelectorAll('[data-delete]').forEach(btn => {
        btn.addEventListener('click', async () => {
            const id = Number(btn.getAttribute('data-delete'));
            if (confirm('Удалить оценку?')) {
                try {
                    await api.delete_grade(id);
                    showToast('Оценка удалена', 'success');
                    render();
                } catch (e: any) {
                    showToast(e.message || 'Ошибка удаления', 'error');
                }
            }
        });
    });
}

function showGradeModal(students: Student[], subjects: Subject[]) {
    if (students.length === 0 || subjects.length === 0) {
        showToast('Сначала добавьте студентов и дисциплины', 'error');
        return;
    }

    const today = new Date().toISOString().split('T')[0];
    const form = `
        <div class="form-group">
            <label class="form-label">Студент</label>
            <select class="form-select" id="f_student">
                ${students.map(s => `<option value="${s.id}">${esc(s.full_name)} (${esc(s.group_name)})</option>`).join('')}
            </select>
        </div>
        <div class="form-group">
            <label class="form-label">Дисциплина</label>
            <select class="form-select" id="f_subject">
                ${subjects.map(s => `<option value="${s.id}">${esc(s.title)}</option>`).join('')}
            </select>
        </div>
        <div class="form-group">
            <label class="form-label">Балл (1-100)</label>
            <input type="number" class="form-input" id="f_score" min="1" max="100" step="0.1" value="85" required>
        </div>
        <div class="form-group">
            <label class="form-label">Дата</label>
            <input type="date" class="form-input" id="f_date" value="${today}" required>
        </div>
    `;

    showModal('Поставить оценку', form, async () => {
        const student_id = Number((document.getElementById('f_student') as HTMLSelectElement).value);
        const subject_id = Number((document.getElementById('f_subject') as HTMLSelectElement).value);
        const score = Number((document.getElementById('f_score') as HTMLInputElement).value);
        const assigned_date = (document.getElementById('f_date') as HTMLInputElement).value;

        if (score < 1 || score > 100) throw new Error('Балл должен быть от 1 до 100');

        await api.create_grade({ student_id, subject_id, score, assigned_date });
        showToast('Оценка добавлена', 'success');
        render();
    });
}

// === REPORTS ===
async function renderReports(content: HTMLElement) {
    const students = await api.get_students();
    const groups = [...new Set(students.map(s => s.group_name))].sort();

    content.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Генерация отчёта</h3>
            </div>
            ${groups.length === 0 ? `
                <div class="empty-state">
                    <div class="empty-state-icon">📭</div>
                    <div class="empty-state-text">Нет групп. Сначала добавьте студентов.</div>
                </div>
            ` : `
                <div class="form-group">
                    <label class="form-label">Группа</label>
                    <select class="form-select" id="r_group">
                        ${groups.map(g => `<option value="${esc(g)}">${esc(g)}</option>`).join('')}
                    </select>
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div class="form-group">
                        <label class="form-label">Дата с</label>
                        <input type="date" class="form-input" id="r_from">
                    </div>
                    <div class="form-group">
                        <label class="form-label">Дата по</label>
                        <input type="date" class="form-input" id="r_to">
                    </div>
                </div>
                <div style="display: flex; gap: 0.75rem;">
                    <button class="btn btn-primary" id="genReportBtn">📊 Сгенерировать</button>
                    <button class="btn btn-secondary" id="exportBtn">📥 Экспорт CSV</button>
                </div>
            `}
        </div>
        <div id="reportResult"></div>
    `;

    document.getElementById('genReportBtn')?.addEventListener('click', async () => {
        const group = (document.getElementById('r_group') as HTMLSelectElement).value;
        const from = (document.getElementById('r_from') as HTMLInputElement).value || undefined;
        const to = (document.getElementById('r_to') as HTMLInputElement).value || undefined;

        try {
            destroyCharts();
            const report = await api.generate_report(group, from, to);
            showReport(report);
        } catch (e: any) {
            showToast(e.message || 'Ошибка генерации', 'error');
        }
    });

    document.getElementById('exportBtn')?.addEventListener('click', async () => {
        const group = (document.getElementById('r_group') as HTMLSelectElement).value;
        const from = (document.getElementById('r_from') as HTMLInputElement).value || undefined;
        const to = (document.getElementById('r_to') as HTMLInputElement).value || undefined;

        try {
            const csv = await api.export_report_csv(group, from, to);
            const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' });
            const url = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = `report_${group}_${new Date().toISOString().split('T')[0]}.csv`;
            link.click();
            URL.revokeObjectURL(url);
            showToast('Отчёт экспортирован', 'success');
        } catch (e: any) {
            showToast(e.message || 'Ошибка экспорта', 'error');
        }
    });
}

function showReport(report: ReportResponse) {
    const resultDiv = document.getElementById('reportResult')!;

    resultDiv.innerHTML = `
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-header"><div class="stat-icon">📊</div></div>
                <div class="stat-value">${report.group_average !== null ? report.group_average.toFixed(1) : '—'}</div>
                <div class="stat-label">Средний балл группы</div>
            </div>
            <div class="stat-card">
                <div class="stat-header"><div class="stat-icon">👨‍🎓</div></div>
                <div class="stat-value">${report.student_averages.length}</div>
                <div class="stat-label">Студентов</div>
            </div>
            <div class="stat-card">
                <div class="stat-header"><div class="stat-icon">📖</div></div>
                <div class="stat-value">${report.subject_averages.length}</div>
                <div class="stat-label">Дисциплин</div>
            </div>
        </div>

        ${report.student_averages.length > 0 ? `
        <div class="card">
            <div class="card-header"><h3 class="card-title">Успеваемость студентов</h3></div>
            <div class="chart-container"><canvas id="studentsChart"></canvas></div>
        </div>
        ` : ''}

        ${report.subject_averages.length > 0 ? `
        <div class="card">
            <div class="card-header"><h3 class="card-title">Средние баллы по дисциплинам</h3></div>
            <div class="chart-container"><canvas id="subjectsChart"></canvas></div>
        </div>
        ` : ''}

        <div class="card">
            <div class="card-header"><h3 class="card-title">Детальная статистика</h3></div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr><th>Студент</th><th>Средний балл</th><th>Оценок</th></tr>
                    </thead>
                    <tbody>
                        ${report.student_averages.map(s => `
                            <tr>
                                <td>${esc(s.student_name)}</td>
                                <td><span class="badge ${s.average_score >= 60 ? 'badge-success' : 'badge-danger'}">${s.average_score.toFixed(1)}</span></td>
                                <td>${s.total_grades}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        </div>
    `;

    const textColor = theme === 'dark' ? '#f1f5f9' : '#0f172a';
    const gridColor = theme === 'dark' ? 'rgba(148,163,184,0.1)' : 'rgba(148,163,184,0.2)';

    // График студентов
    const studentsCanvas = document.getElementById('studentsChart') as HTMLCanvasElement;
    if (studentsCanvas && report.student_averages.length > 0) {
        const chart = new Chart(studentsCanvas, {
            type: 'bar',
            data: {
                labels: report.student_averages.map(s => s.student_name),
                datasets: [{
                    label: 'Средний балл',
                    data: report.student_averages.map(s => s.average_score),
                    backgroundColor: report.student_averages.map(s =>
                        s.average_score >= 60 ? 'rgba(16, 185, 129, 0.8)' : 'rgba(239, 68, 68, 0.8)'
                    ),
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: { beginAtZero: true, max: 100, ticks: { color: textColor }, grid: { color: gridColor } },
                    x: { ticks: { color: textColor }, grid: { display: false } }
                }
            }
        });
        charts.push(chart);
    }

    // График дисциплин
    const subjectsCanvas = document.getElementById('subjectsChart') as HTMLCanvasElement;
    if (subjectsCanvas && report.subject_averages.length > 0) {
        const chart = new Chart(subjectsCanvas, {
            type: 'bar',
            data: {
                labels: report.subject_averages.map(s => s.subject_title),
                datasets: [{
                    label: 'Средний балл',
                    data: report.subject_averages.map(s => s.average_score),
                    backgroundColor: 'rgba(59, 130, 246, 0.8)',
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: { beginAtZero: true, max: 100, ticks: { color: textColor }, grid: { color: gridColor } },
                    x: { ticks: { color: textColor }, grid: { display: false } }
                }
            }
        });
        charts.push(chart);
    }
}

// === INIT ===
async function init() {
    // Ждём готовности API
    let attempts = 0;
    while (!(window as any).pywebview?.api && attempts < 100) {
        await new Promise(r => setTimeout(r, 100));
        attempts++;
    }

    if (!(window as any).pywebview?.api) {
        document.getElementById('content')!.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">⚠️</div>
                <div class="empty-state-text">Не удалось подключиться к бэкенду</div>
            </div>
        `;
        return;
    }

    initTheme();
    setupNavigation();
    render();
}

init();