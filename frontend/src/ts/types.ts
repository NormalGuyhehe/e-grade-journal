export interface Student {
    id: number;
    full_name: string;
    group_name: string;
}

export interface Subject {
    id: number;
    title: string;
}

export interface Grade {
    id: number;
    student_id: number;
    subject_id: number;
    score: number;
    assigned_date: string;
    student_name?: string;
    subject_title?: string;
}

export interface StudentAverage {
    student_id: number;
    student_name: string;
    group_name: string;
    average_score: number;
    total_grades: number;
}

export interface ReportResponse {
    group_name: string;
    period_from: string | null;
    period_to: string | null;
    student_averages: StudentAverage[];
    subject_averages: { subject_id: number; subject_title: string; average_score: number; total_grades: number }[];
    group_average: number | null;
}