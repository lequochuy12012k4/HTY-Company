export interface PaginationMeta {
  current_page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface PaginatedResponse<T> {
  pagination: PaginationMeta;
  results: T[];
}

export type FieldErrors = Record<string, string | string[]>;