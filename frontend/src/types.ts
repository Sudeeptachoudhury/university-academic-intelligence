export type Band = "weak" | "moderate" | "strong" | "untested";

export interface AuthResponse {
  token: string;
  email: string;
  is_admin: boolean;
}

export interface Topic {
  id: number;
  name: string;
}

export interface Subject {
  id: number;
  name: string;
  topics: Topic[];
}

export interface Student {
  id: number;
  name: string;
  university: string;
  branch: string;
  semester: number;
  target_pct: number;
  exam_date: string | null;
  subjects: Subject[];
}

export interface StudentSummary {
  id: number;
  name: string;
  branch: string;
  semester: number;
}

export interface SubjectAnalysis {
  id: number;
  name: string;
  avg: number | null;
  tests: number;
  slope: number;
  predicted: number | null;
  band: Band;
  history: number[];
}

export interface TopicAnalysis {
  id: number;
  subject: string;
  subject_id: number;
  topic: string;
  avg: number | null;
  attempts: number;
  band: Band;
}

export interface Analysis {
  subjects: SubjectAnalysis[];
  topics: TopicAnalysis[];
  weak_subjects: string[];
  weak_topics: string[];
}

export interface Dashboard {
  overall: number | null;
  target: number;
  gap: number | null;
  days_left: number | null;
  streak: number;
  xp: number;
  level: number;
  xp_into: number;
  hours_week: number;
  tests: number;
  weak_count: number;
  next: { text: string; go: string };
  subjects: SubjectAnalysis[];
  badges: { label: string; icon: string; earned: boolean }[];
}

export interface Summary {
  overall: number | null;
  tests: number;
  weak: number;
  streak: number;
  timeline: { date: string; avg: number }[];
  focus: string | null;
}

export interface Mark {
  id: number;
  subject: string;
  topic: string | null;
  test: string;
  pct: number;
  date: string;
}

export interface PlanSession {
  subject: string;
  topic: string;
  priority: string;
  focus: string;
  note: string;
  hours: number;
}

export interface StudyPlan {
  weekly_hours: number;
  sessions: PlanSession[];
  schedule: Record<string, PlanSession[]>;
  note?: string;
}

export interface MarkIn {
  student_id: number;
  subject_id: number;
  topic_id: number | null;
  test_name: string;
  score: number;
  max_score: number;
  taken_on: string | null;
}

export type Catalog = Record<string, string[]>;
