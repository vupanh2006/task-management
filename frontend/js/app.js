import { api, session } from "./api.js";
import { $, addDays, el, formatDay, icon, relativeDay, toast } from "./ui.js";

const STATUS = { todo: "Cần làm", in_progress: "Đang làm", done: "Hoàn thành" };
const PRIORITY = { low: "Thấp", medium: "Trung bình", high: "Cao" };
const VIEWS = ["tong-quan", "cong-viec", "ca-nhan"];
const PAGE_SIZE = 10;

let user = null;
let page = 1;
let authMode = "login";
let today = new Date().toLocaleDateString("en-CA", { timeZone: "Asia/Ho_Chi_Minh" }); // dạng YYYY-MM-DD
let requestNo = 0; // để bỏ qua kết quả tìm kiếm cũ về trễ

/** Gọi API và báo lỗi. errorBox: hiện lỗi trong biểu mẫu; không có thì hiện thông báo nổi. */
async function run(action, errorBox) {
  if (errorBox) errorBox.textContent = "";
  try {
    return await action();
  } catch (err) {
    if (err.status === 401 && user) return logout(err.message);
    if (!("status" in err)) console.error(err);
    if (errorBox) errorBox.textContent = err.message;
    else toast(err.message, true);
  }
}

/** Gắn xử lý cho biểu mẫu và khoá nút gửi trong lúc chờ, tránh bấm hai lần tạo hai bản ghi. */
function onSubmit(selector, handler) {
  const form = $(selector);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = $("button:not([type=button])", form);
    if (button.disabled) return;
    button.disabled = true;
    await run(() => handler(Object.fromEntries(new FormData(form)), form), $(".form-error", form));
    button.disabled = false;
  });
}

function need(condition, message) {
  if (!condition) throw Object.assign(new Error(message), { status: 422 });
}

/* ---------- Đăng nhập, đăng ký ---------- */

function showAuth(mode) {
  authMode = mode;
  const isLogin = mode === "login";
  $("#shell").hidden = true;
  $("#auth").hidden = false;
  $("#auth-title").textContent = isLogin ? "Đăng nhập" : "Tạo tài khoản";
  $("#auth-submit").textContent = isLogin ? "Đăng nhập" : "Tạo tài khoản";
  $("#auth-switch-text").textContent = isLogin ? "Chưa có tài khoản?" : "Đã có tài khoản?";
  $("#auth-switch").textContent = isLogin ? "Tạo tài khoản" : "Đăng nhập";
  $("#auth-name-field").hidden = isLogin;
  $("#auth-hint").hidden = isLogin;
  $("#auth-form").password.autocomplete = isLogin ? "current-password" : "new-password";
  $("#auth-form .form-error").textContent = "";
}

onSubmit("#auth-form", async (data, form) => {
  if (authMode === "register") {
    need(data.full_name.trim(), "Hãy nhập họ tên.");
    need(form.email.value && form.email.checkValidity(), "Email chưa đúng, ví dụ: ten@gmail.com.");
    need(data.password.length >= 8, "Mật khẩu cần ít nhất 8 ký tự.");
  } else {
    delete data.full_name;
    need(data.email && data.password, "Hãy nhập email và mật khẩu.");
  }
  const result = await api(`/auth/${authMode}`, { method: "POST", body: data });
  session.token = result.access_token;
  form.reset();
  history.replaceState(null, "", "#tong-quan");
  enter(result.user);
});

$("#auth-switch").addEventListener("click", () => showAuth(authMode === "login" ? "register" : "login"));

function enter(currentUser) {
  user = currentUser;
  $("#who").textContent = user.full_name;
  $("#auth").hidden = true;
  $("#shell").hidden = false;
  route();
}

function logout(message) {
  session.token = null;
  user = null;
  document.querySelectorAll("dialog[open]").forEach((d) => d.close());
  $("#rows").replaceChildren();
  $("#week").replaceChildren();
  $("#filters").reset();
  showAuth("login");
  toast(message || "Đã đăng xuất.", Boolean(message));
}

/* ---------- Chuyển trang ---------- */

function route() {
  if (!user) return;
  const name = VIEWS.includes(location.hash.slice(1)) ? location.hash.slice(1) : VIEWS[0];
  for (const view of VIEWS) {
    $(`#view-${view}`).hidden = view !== name;
    const link = $(`nav a[href="#${view}"]`);
    view === name ? link.setAttribute("aria-current", "page") : link.removeAttribute("aria-current");
  }
  if (name === "ca-nhan") {
    $("#profile-form").full_name.value = user.full_name;
    $("#profile-form").email.value = user.email;
  }
  refresh();
}
window.addEventListener("hashchange", route);

function refresh() {
  if (!user) return;
  showBuild();
  if (!$("#view-tong-quan").hidden) return run(loadDashboard);
  if (!$("#view-cong-viec").hidden) return run(loadTasks);
}

/** Hiện phiên bản và tên Pod backend vừa trả lời. */
async function showBuild() {
  const [web, server] = await Promise.all([
    fetch("version.json", { cache: "no-store" }).then((r) => r.json()).catch(() => null),
    api("/info").catch(() => null),
  ]);
  $("#fe-version").textContent = web?.version ?? "không rõ";
  $("#be-version").textContent = server?.version ?? "mất kết nối";
  $("#be-pod").textContent = server?.pod ?? "không rõ";
}

/* ---------- Tổng quan ---------- */

async function loadDashboard() {
  const s = await api("/tasks/stats");
  today = s.today;
  $("#dash-date").textContent = formatDay(today, { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  $("#dash-title").textContent =
    s.total === 0 ? `Chào ${user.full_name}, hãy ghi việc đầu tiên`
    : s.not_done === 0 ? "Mọi việc đã xong"
    : s.overdue ? `Còn ${s.not_done} việc, trong đó ${s.overdue} việc quá hạn`
    : `Còn ${s.not_done} việc chưa xong`;

  $("#s-total").textContent = s.total;
  $("#s-done").textContent = s.done;
  $("#s-doing").textContent = s.in_progress;
  $("#s-todo").textContent = s.todo;
  $("#s-open").textContent = s.not_done;
  $("#s-bar .done").style.flexGrow = s.done;
  $("#s-bar .doing").style.flexGrow = s.in_progress;
  $("#s-bar .todo").style.flexGrow = s.todo;
  $("#s-bar").setAttribute("aria-label", `Hoàn thành ${s.done} trên ${s.total} công việc`);

  const column = (title, note, tasks, className = "") =>
    el("div", { className: `day ${className}` }, el("h3", {}, title, el("span", { textContent: note })),
      ...tasks.map((t) => el("button", { className: "slip", onclick: () => openTask(t) }, t.title,
        el("small", { textContent: className === "late" ? relativeDay(today, t.due_date) : `Ưu tiên ${PRIORITY[t.priority].toLowerCase()}` }))));

  const late = s.upcoming.filter((t) => t.due_date < today);
  const days = Array.from({ length: 7 }, (_, i) => addDays(today, i)).map((d, i) => {
    const weekday = formatDay(d, { weekday: "long" });
    return column(i === 0 ? "Hôm nay" : weekday, d.slice(5).split("-").reverse().join("/"),
      s.upcoming.filter((t) => t.due_date === d), i === 0 ? "today" : "");
  });
  if (late.length) days.unshift(column("Quá hạn", `${late.length} việc`, late, "late"));
  $("#week").classList.toggle("has-late", late.length > 0);
  $("#week").replaceChildren(...days);
}

/* ---------- Danh sách công việc ---------- */

async function loadTasks() {
  const no = ++requestNo;
  const filters = Object.fromEntries([...new FormData($("#filters"))].filter(([, v]) => v.trim()));
  const data = await api(`/tasks?${new URLSearchParams({ ...filters, page, page_size: PAGE_SIZE })}`);
  if (no !== requestNo) return;

  const pages = Math.max(1, Math.ceil(data.total / PAGE_SIZE));
  if (page > pages) { page = pages; return loadTasks(); } // vừa xoá dòng cuối của trang cuối

  $("#rows").replaceChildren(...data.items.map(row));
  $(".tasks").hidden = data.total === 0;
  $("#pager").hidden = data.total <= PAGE_SIZE;
  $("#pager-text").textContent = `Trang ${page}/${pages}, ${data.total} công việc`;
  $("[data-action=prev]").disabled = page === 1;
  $("[data-action=next]").disabled = page === pages;

  const filtered = filters.q || filters.status || filters.priority;
  $("#empty").hidden = data.total > 0;
  $("#empty").replaceChildren(
    el("p", { textContent: filtered ? "Không có công việc nào khớp với bộ lọc." : "Chưa có công việc nào. Bấm “Thêm công việc” để bắt đầu." }),
    filtered ? el("button", { className: "btn", textContent: "Xoá bộ lọc", onclick: () => { $("#filters").reset(); page = 1; run(loadTasks); } }) : null);
}

function row(t) {
  const isDone = t.status === "done";
  const late = !isDone && t.due_date && t.due_date < today;

  const check = el("input", { type: "checkbox", checked: isDone, ariaLabel: `Hoàn thành: ${t.title}`,
    onchange: (e) => changeStatus(t, e.target.checked ? "done" : "todo") });
  const status = el("select", { className: `s-${t.status}`, ariaLabel: `Trạng thái: ${t.title}`,
    onchange: (e) => changeStatus(t, e.target.value) },
    ...Object.entries(STATUS).map(([value, text]) => el("option", { value, text, selected: value === t.status })));

  return el("tr", { className: isDone ? "done" : "" },
    el("td", { className: "t-check" }, check),
    el("td", { className: "t-name" }, el("b", { textContent: t.title }), t.description ? el("p", { textContent: t.description }) : null),
    el("td", { className: "t-status" }, status),
    el("td", { className: "t-prio" }, el("span", { className: `prio ${t.priority}` }, el("i"), el("i"), el("i"), PRIORITY[t.priority])),
    el("td", { className: late ? "t-due late" : "t-due" }, t.due_date ? formatDay(t.due_date) : "Không có hạn",
      t.due_date && !isDone ? el("small", { textContent: relativeDay(today, t.due_date) }) : null),
    el("td", { className: "t-act" },
      el("button", { className: "icon-btn", ariaLabel: `Sửa: ${t.title}`, title: "Sửa", onclick: () => openTask(t) }, icon("edit")),
      el("button", { className: "icon-btn del", ariaLabel: `Xoá: ${t.title}`, title: "Xoá", onclick: () => askDelete(t) }, icon("trash"))));
}

async function changeStatus(task, status) {
  const ok = await run(() => api(`/tasks/${task.id}/status`, { method: "PATCH", body: { status } }));
  if (ok) toast(`Đã chuyển sang “${STATUS[status]}”.`);
  refresh(); // nếu lỗi, vẽ lại để ô chọn trở về đúng giá trị đang lưu
}

let typing;
$("#filters").addEventListener("input", (e) => {
  clearTimeout(typing);
  typing = setTimeout(() => { page = 1; run(loadTasks); }, e.target.name === "q" ? 300 : 0); // chờ gõ xong mới tìm
});
$("#filters").addEventListener("submit", (e) => e.preventDefault());

/* ---------- Thêm, sửa, xoá ---------- */

let editing = null;

function openTask(task = null) {
  editing = task;
  const form = $("#task-form");
  form.reset();
  $(".form-error", form).textContent = "";
  $("#task-dialog-title").textContent = task ? "Sửa công việc" : "Thêm công việc";
  $("#task-submit").textContent = task ? "Lưu thay đổi" : "Thêm công việc";
  const values = task ?? { title: "", description: "", status: "todo", priority: "medium", due_date: null };
  for (const name of ["title", "description", "status", "priority", "due_date"]) form.elements[name].value = values[name] ?? "";
  $("#task-dialog").showModal();
}

onSubmit("#task-form", async (data, form) => {
  need(data.title.trim(), "Hãy nhập tên công việc.");
  need(form.elements.due_date.checkValidity(), "Hạn hoàn thành chưa đúng.");
  data.due_date ||= null;
  await api(editing ? `/tasks/${editing.id}` : "/tasks", { method: editing ? "PUT" : "POST", body: data });
  $("#task-dialog").close();
  toast(editing ? "Đã lưu thay đổi." : "Đã thêm công việc.");
  refresh();
});

function askDelete(task) {
  $("#confirm-name").textContent = task.title;
  $("#confirm-ok").onclick = async () => {
    $("#confirm-dialog").close();
    await run(async () => { await api(`/tasks/${task.id}`, { method: "DELETE" }); toast("Đã xoá công việc."); });
    refresh();
  };
  $("#confirm-dialog").showModal();
}

/* ---------- Cá nhân ---------- */

onSubmit("#profile-form", async (data) => {
  need(data.full_name.trim(), "Hãy nhập họ tên.");
  user = await api("/me", { method: "PUT", body: data });
  $("#who").textContent = user.full_name;
  toast("Đã lưu thông tin.");
});

onSubmit("#password-form", async (data, form) => {
  need(data.current_password, "Hãy nhập mật khẩu hiện tại.");
  need(data.new_password.length >= 8, "Mật khẩu mới cần ít nhất 8 ký tự.");
  await api("/me/password", { method: "PUT", body: data });
  form.reset();
  toast("Đã đổi mật khẩu.");
});

/* ---------- Nút bấm chung và khởi động ---------- */

const ACTIONS = {
  "new-task": () => openTask(),
  "close-dialog": (button) => button.closest("dialog").close(),
  logout: () => logout(),
  prev: () => { page--; run(loadTasks); },
  next: () => { page++; run(loadTasks); },
};
document.addEventListener("click", (e) => {
  const button = e.target.closest("[data-action]");
  if (button) ACTIONS[button.dataset.action](button);
});

if (session.token) {
  api("/me").then(enter).catch((err) => {
    showAuth("login");
    if (err.status === 401) session.token = null; // token hết hạn; lỗi mạng thì giữ lại
    else toast(err.message, true);
  });
} else {
  showAuth("login");
}
