// Các hàm giao diện dùng chung.

export const $ = (selector, root = document) => root.querySelector(selector);

/** Tạo phần tử. Chữ luôn được gán bằng textContent nên nội dung người dùng nhập
 *  không thể biến thành mã HTML (chống tấn công XSS). */
export function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.filter((c) => c != null));
  return node;
}

export function icon(name) {
  const NS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(NS, "svg");
  const use = document.createElementNS(NS, "use");
  svg.setAttribute("aria-hidden", "true");
  use.setAttribute("href", `#i-${name}`);
  svg.append(use);
  return svg;
}

export function toast(message, isError = false) {
  const box = el("div", { className: isError ? "toast error" : "toast" }, icon(isError ? "alert" : "check"), message);
  $("#toasts").append(box);
  setTimeout(() => box.remove(), isError ? 6000 : 3500);
}

// Ngày từ API có dạng "2026-12-23". Tính theo UTC để không bị lệch ngày do múi giờ.
export const parseDay = (iso) => new Date(`${iso}T00:00:00Z`);
export const addDays = (iso, n) => new Date(parseDay(iso).getTime() + n * 864e5).toISOString().slice(0, 10);
export const daysBetween = (from, to) => Math.round((parseDay(to) - parseDay(from)) / 864e5);
export const formatDay = (iso, options = { day: "2-digit", month: "2-digit", year: "numeric" }) =>
  parseDay(iso).toLocaleDateString("vi-VN", { timeZone: "UTC", ...options });

export function relativeDay(today, iso) {
  const n = daysBetween(today, iso);
  if (n === 0) return "Hôm nay";
  if (n === 1) return "Ngày mai";
  return n < 0 ? `Quá hạn ${-n} ngày` : `Còn ${n} ngày`;
}
