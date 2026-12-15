export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface ExplanationDraft {
  explanatory_id: number;
  id_pari: number;
  discipline_name: string;
  absence_date: string;
  status: string;
}

export interface ExplanationForAdmin {
  explanatory_id: number;
  student_id: number;
  student_name: string;
  discipline_name: string;
  absence_date: string;
  cause: string | null;
  actions: string | null;
  status: string;
  file_path: string | null;
  date_write: string | null;
}

export interface GroupedExplanations {
  group_name: string;
  explanations: ExplanationForAdmin[];
}
