import type { Student, Subject, Grade, ReportResponse } from './types';

declare global {
    interface Window {
        pywebview: {
            api: {
                get_students(group_name?: string): Promise<Student[]>;
                create_student(data: { full_name: string; group_name: string }): Promise<Student>;
                update_student(id: number, data: { full_name?: string; group_name?: string }): Promise<Student>;
                delete_student(id: number): Promise<{ success: boolean }>;
                get_subjects(): Promise<Subject[]>;
                create_subject(data: { title: string }): Promise<Subject>;
                update_subject(id: number, data: { title?: string }): Promise<Subject>;
                delete_subject(id: number): Promise<{ success: boolean }>;
                get_grades(student_id?: number, subject_id?: number, date_from?: string, date_to?: string): Promise<Grade[]>;
                create_grade(data: { student_id: number; subject_id: number; score: number; assigned_date: string }): Promise<Grade>;
                delete_grade(id: number): Promise<{ success: boolean }>;
                generate_report(group_name: string, date_from?: string, date_to?: string): Promise<ReportResponse>;
            };
        };
    }
}

// Используем Proxy для ленивой инициализации
export const api = new Proxy({} as Window['pywebview']['api'], {
    get(target, prop: keyof Window['pywebview']['api']) {
        if (!window.pywebview || !window.pywebview.api) {
            throw new Error('pywebview API not ready. Please wait for initialization.');
        }
        return window.pywebview.api[prop];
    }
});