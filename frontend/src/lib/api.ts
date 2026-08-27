export interface PredictResponse {
  text: string;
  is_disaster: boolean;
  label: "disaster" | "not disaster";
  score: number;
}

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function predict(text: string): Promise<PredictResponse> {
  const response = await fetch(`${API_URL}/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });

  if (!response.ok) {
    throw new Error(`Prediction request failed with status ${response.status}`);
  }

  return response.json();
}
