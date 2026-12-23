// Mọi lời gọi tới Backend đi qua đây. Đường dẫn là "/api/..." vì API và giao diện nằm chung một địa chỉ,
// nên không phải ghi cứng tên miền: chạy trên máy hay trên cloud đều dùng được.

const KEY = "taskapp.token";

export const session = {
  get token() { return localStorage.getItem(KEY); },
  set token(value) { value ? localStorage.setItem(KEY, value) : localStorage.removeItem(KEY); },
};

export class ApiError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}

export async function api(path, { method = "GET", body } = {}) {
  const headers = {};
  if (body) headers["Content-Type"] = "application/json";
  if (session.token) headers.Authorization = `Bearer ${session.token}`;

  let res;
  try {
    res = await fetch(`/api${path}`, { method, headers, body: body && JSON.stringify(body), signal: AbortSignal.timeout(15000) });
  } catch {
    throw new ApiError("Không kết nối được máy chủ. Kiểm tra mạng rồi thử lại.", 0);
  }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => null); // nền tảng cloud có thể báo lỗi bằng HTML, không phải JSON
  if (!res.ok || data === null) {
    const message = typeof data?.detail === "string" ? data.detail : "Máy chủ đang bận. Thử lại sau ít phút.";
    throw new ApiError(message, res.status);
  }
  return data;
}
