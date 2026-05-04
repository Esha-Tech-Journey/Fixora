export interface Comment {
  id: number;
  text: string;
  author: {
    id: number;
    username: string;
    email?: string;
  };
  issue: {
    id: number;
    title?: string;
  };
  created_at: string;
}
