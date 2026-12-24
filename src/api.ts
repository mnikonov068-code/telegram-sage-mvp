const stored = localStorage.getItem('sage-api-url');
export const apiBase = stored ? stored.replace(/\/$/, '') : (location.hostname === 'localhost' || location.hostname === '127.0.0.1' ? '' : 'http://127.0.0.1:8787');

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Ошибка ${response.status}`);
  }
  return response.json() as Promise<T>;
}
