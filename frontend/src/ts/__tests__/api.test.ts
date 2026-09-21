import { describe, it, expect, vi, beforeEach } from 'vitest';

// Мокаем window.pywebview перед каждым тестом
const mockApi = {
    get_students: vi.fn(),
    create_student: vi.fn(),
    update_student: vi.fn(),
    delete_student: vi.fn(),
    get_subjects: vi.fn(),
    create_subject: vi.fn(),
    delete_subject: vi.fn(),
    get_grades: vi.fn(),
    create_grade: vi.fn(),
    delete_grade: vi.fn(),
    generate_report: vi.fn(),
    export_report_csv: vi.fn(),
};

// Используем configurable: true, чтобы можно было переопределять в тестах
Object.defineProperty(window, 'pywebview', {
    value: { api: mockApi },
    writable: true,
    configurable: true,
});

describe('API Proxy', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        // Сбрасываем кэш модулей, чтобы каждый тест импортировал заново
        vi.resetModules();
    });

    it('should call get_students on mock', async () => {
        mockApi.get_students.mockResolvedValue([]);
        
        const { api } = await import('../api');
        await api.get_students();
        
        expect(mockApi.get_students).toHaveBeenCalled();
    });

    it('should call create_student with data', async () => {
        mockApi.create_student.mockResolvedValue({ id: 1, full_name: 'Test', group_name: 'Test' });
        
        const { api } = await import('../api');
        await api.create_student({ full_name: 'Test', group_name: 'Test' });
        
        expect(mockApi.create_student).toHaveBeenCalledWith({ full_name: 'Test', group_name: 'Test' });
    });

    it('should throw error if pywebview is not ready', async () => {
        // Временно заменяем pywebview на undefined
        Object.defineProperty(window, 'pywebview', {
            value: undefined,
            writable: true,
            configurable: true,
        });
        
        const { api } = await import('../api');
        
        expect(() => api.get_students()).toThrow('pywebview API not ready');
        
        // Восстанавливаем для следующих тестов
        Object.defineProperty(window, 'pywebview', {
            value: { api: mockApi },
            writable: true,
            configurable: true,
        });
    });
});