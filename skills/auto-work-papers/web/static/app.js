const state = {
  meta: null,
  sessionId: null,
  records: [],
  fields: [],
  sources: [],
  target: "local",
  docsProvider: "kingsoft",
  flowStep: "collect",
  lastSummary: null,
  pendingDependencyKind: null,
};

const coreFields = [
  "序号",
  "tfs需求号",
  "系统/模块",
  "问题描述",
  "影响度",
  "紧急度",
  "优先级别",
  "底稿类型",
  "底稿状态",
  "解决办法",
  "处理责任人",
  "提出科室",
  "提出人",
  "提出日期",
  "计划解决日期",
  "变更计划日期(变更后日期)",
  "实际解决日期",
  "错误截图",
];

const docsCopy = {
  kingsoft: {
    title: "金山文档",
    steps: [
      "优先使用 KDocs CLI：先在本机执行 kdocs-cli auth login 或 auth set-token，页面里只填 file_id 和工作表定位信息即可。",
      "KDocs CLI 会先读取工作表信息，再调用 sheet.update-range-data 写入，写完自动回读范围做校验。",
      "如果必须走开放平台 HTTP，再准备 access_token、file_token、sheet_idx 或 sheet_id，以及对应接口地址模板。",
      "普通工作表请求体使用 ranges[]；KSheet 记录模式使用 records[].fields。",
    ],
    links: [],
  },
  tencent: {
    title: "腾讯文档",
    steps: [
      "在腾讯文档开放平台创建应用，通过 OAuth 获取 Access Token，同时保存 Client ID 和 Open ID。",
      "准备在线表格 fileId 与 sheetId，权限使用 scope.sheet 或 scope.sheet.editable。",
      "写入接口为 POST /openapi/spreadsheet/v3/files/{fileId}/batchUpdate，请求头携带 Access-Token、Client-Id、Open-Id。",
      "请求体使用 requests[].updateRangeRequest.gridData.rows 写入二维表格数据。",
    ],
    links: [],
  },
};

function $(selector) {
  return document.querySelector(selector);
}

function $all(selector) {
  return [...document.querySelectorAll(selector)];
}

async function loadMeta() {
  const excel = encodeURIComponent($("#excelPath").value.trim());
  const res = await fetch(`/api/meta?excel=${excel}`);
  const data = await res.json();
  state.meta = data;
  if (data.cloud_sources) {
    for (const provider of Object.keys(docsCopy)) {
      docsCopy[provider].links = data.cloud_sources[provider]?.docs || [];
      docsCopy[provider].notes = data.cloud_sources[provider]?.notes || [];
    }
  }
  $("#connectionStatus").textContent = data.ok ? `已读取：${data.sheet_name}` : "底稿格式读取失败";
  renderSupportedFormats(data.supported_formats || []);
  renderDocs();
}

function renderSupportedFormats(groups) {
  const host = $("#formatChips");
  if (!host) return;
  host.innerHTML = groups.map((group) => `
    <span class="format-chip">
      <strong>${escapeHtml(group.label)}</strong>
      <small>${escapeHtml(group.extensions)}</small>
    </span>
  `).join("");
}

function setFlowStep(step) {
  state.flowStep = step;
  const order = ["collect", "review", "target", "done"];
  const currentIndex = order.indexOf(step);
  $all(".workflow-step").forEach((button) => {
    const index = order.indexOf(button.dataset.flowStep);
    button.classList.toggle("active", index === currentIndex);
    button.classList.toggle("done", index >= 0 && index < currentIndex);
    button.disabled = index > currentIndex && !canJumpTo(button.dataset.flowStep);
  });
  updateTargetState();
}

function canJumpTo(step) {
  if (step === "collect") return true;
  if (step === "review") return Boolean(state.sessionId);
  if (step === "target") return Boolean(state.sessionId);
  if (step === "done") return false;
  return false;
}

function updateTargetState() {
  const hasPreview = Boolean(state.sessionId);
  const confirmed = Boolean($("#humanConfirmed")?.checked);
  const importButton = $("#importButton");
  const stateBox = $("#targetState");
  if (!importButton || !stateBox) return;

  importButton.disabled = !hasPreview || !confirmed;
  if (!hasPreview) {
    stateBox.textContent = "请先完成第 1 步生成待确认底稿。";
    stateBox.className = "target-state";
    return;
  }
  if (!confirmed) {
    stateBox.textContent = "请在第 2 步核对记录后勾选人工确认。";
    stateBox.className = "target-state warn";
    return;
  }
  stateBox.textContent = state.target === "cloud" ? "已准备导入云端共享文档。" : "已准备写入本地工作底稿 Excel。";
  stateBox.className = "target-state ok";
}

function renderDocs() {
  const doc = docsCopy[state.docsProvider];
  const links = doc.links.map((item) => `<li><a href="${item.url}" target="_blank" rel="noreferrer">${item.label}</a></li>`).join("");
  const notes = (doc.notes || []).map((item) => `<li>${item}</li>`).join("");
  $("#docsContent").innerHTML = `
    <div class="doc-card">
      <h3>${doc.title}接入方法</h3>
      <ol>${doc.steps.map((item) => `<li>${item}</li>`).join("")}</ol>
      ${notes ? `<ul>${notes}</ul>` : ""}
      <ul>${links}</ul>
    </div>
  `;
}

function updateFileSummary() {
  const files = [...$("#fileInput").files];
  $("#fileSummary").textContent = files.length ? files.map((file) => file.name).join("、") : "未选择文件";
}

async function previewRecords(event) {
  event.preventDefault();
  setResult("");
  setValidation("");
  setInputMessage("");
  const form = $("#previewForm");
  const formData = new FormData(form);
  const button = form.querySelector("button[type='submit']");
  button.disabled = true;
  button.textContent = "生成中...";
  try {
    const res = await fetch("/api/preview", { method: "POST", body: formData });
    const data = await res.json();
    if (!data.ok) throw new Error(data.error || "生成失败");
    state.sessionId = data.session_id;
    state.records = data.records;
    state.fields = visibleFields(data.fields);
    state.sources = data.sources || [];
    state.lastSummary = data.summary;
    renderRecordsTable(data.records, state.fields);
    renderValidation(data.validations);
    renderSources(state.sources);
    renderReviewStats(data.summary, data.validations, state.sources);
    $("#reviewPanel").hidden = false;
    $("#reviewSummary").textContent = `共 ${data.summary.count} 条，模块：${data.summary.modules.join("、")}；类型：${data.summary.types.join("、")}`;
    const sourceErrors = (data.source_errors || [])
      .map((item) => `<div class="notice warn">${escapeHtml(item)}</div>`)
      .join("");
    setInputMessage(`<div class="notice ok">已生成 ${data.summary.count} 条待确认底稿，请在下方人工确认区核对。</div>${sourceErrors}`);
    setFlowStep("review");
    $("#reviewPanel").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) {
    const message = error.message || "生成失败";
    if (isDependencyError(message)) {
      state.pendingDependencyKind = dependencyKindFromMessage(message);
      setInputMessage(dependencyInstallPrompt(message, state.pendingDependencyKind));
    } else {
      setInputMessage(`<div class="notice error">${escapeHtml(message)}</div>`);
    }
    if (!$("#reviewPanel").hidden) {
      setValidation(`<div class="notice error">${escapeHtml(message)}</div>`);
    }
  } finally {
    button.disabled = false;
    button.textContent = "生成待确认底稿";
  }
}

function visibleFields(fields) {
  const ordered = fields?.length ? fields : coreFields;
  return coreFields.filter((field) => ordered.includes(field));
}

function renderRecordsTable(records, fields) {
  const thead = $("#recordsTable thead");
  const tbody = $("#recordsTable tbody");
  thead.innerHTML = `<tr>${fields.map((field) => `<th>${escapeHtml(field)}</th>`).join("")}<th>操作</th></tr>`;
  tbody.innerHTML = records.map((record, rowIndex) => rowHtml(record, fields, rowIndex)).join("");
}

function rowHtml(record, fields, rowIndex) {
  const cells = fields.map((field) => {
    const value = record[field] ?? "";
    return `<td>${fieldEditor(field, value, rowIndex)}</td>`;
  }).join("");
  return `<tr data-row="${rowIndex}">${cells}<td><button class="ghost-button danger" type="button" data-remove="${rowIndex}" title="删除行">×</button></td></tr>`;
}

function fieldEditor(field, value, rowIndex) {
  const dropdowns = state.meta?.dropdowns || {};
  const options = dropdowns[field] || [];
  const safeField = escapeHtml(field);
  const safeValue = escapeHtml(String(value ?? ""));
  if (options.length) {
    const found = options.includes(String(value ?? ""));
    const optionHtml = [
      `<option value=""></option>`,
      found ? "" : `<option value="${safeValue}" selected>${safeValue}</option>`,
      ...options.map((option) => {
        const selected = String(option) === String(value ?? "") ? " selected" : "";
        return `<option value="${escapeHtml(option)}"${selected}>${escapeHtml(option)}</option>`;
      }),
    ].join("");
    return `<select class="cell-editor" data-row="${rowIndex}" data-field="${safeField}">${optionHtml}</select>`;
  }
  if (field === "问题描述" || field === "解决办法") {
    return `<textarea class="cell-editor text" data-row="${rowIndex}" data-field="${safeField}" rows="2">${safeValue}</textarea>`;
  }
  return `<input class="cell-editor" data-row="${rowIndex}" data-field="${safeField}" value="${safeValue}" />`;
}

function collectRecords() {
  const records = [];
  $all("#recordsTable tbody tr").forEach((tr) => {
    const record = {};
    tr.querySelectorAll("[data-field]").forEach((input) => {
      record[input.dataset.field] = input.value.trim();
    });
    records.push(record);
  });
  state.records = records;
  return records;
}

function renderSources(sources) {
  const tabs = $("#sourceTabs");
  const textBox = $("#sourceText");
  if (!sources.length) {
    tabs.innerHTML = "";
    textBox.textContent = "暂无解析原文。";
    return;
  }
  tabs.innerHTML = sources.map((source, index) => `
    <button class="source-tab${index === 0 ? " active" : ""}" type="button" data-source="${index}">
      ${escapeHtml(source.name)} · ${source.records_count}条
    </button>
  `).join("");
  setSourceText(0);
}

function renderReviewStats(summary, validations, sources) {
  const host = $("#reviewStats");
  if (!host || !summary) return;
  const errors = validations.reduce((sum, item) => sum + item.errors.length, 0);
  const warnings = validations.reduce((sum, item) => sum + item.warnings.length, 0);
  host.innerHTML = [
    statCard("记录", summary.count, "待确认底稿"),
    statCard("来源", sources.length, "解析材料"),
    statCard("错误", errors, errors ? "需处理" : "已通过"),
    statCard("警告", warnings, warnings ? "建议复核" : "无警告"),
  ].join("");
}

function statCard(label, value, hint) {
  return `
    <div class="summary-card">
      <span>${escapeHtml(label)}</span>
      <strong>${escapeHtml(value)}</strong>
      <small>${escapeHtml(hint)}</small>
    </div>
  `;
}

function setSourceText(index) {
  const source = state.sources[index];
  if (!source) return;
  $all(".source-tab").forEach((button) => button.classList.toggle("active", Number(button.dataset.source) === index));
  $("#sourceText").textContent = [
    `来源：${source.name}`,
    `解析器：${source.parser} / ${source.type} / ${source.chars}字`,
    "",
    source.text || "未提取到原文",
  ].join("\n");
}

async function validateRows(autoFix = false) {
  if (!state.records.length) {
    setValidation(`<div class="notice warn">当前没有可校验记录。</div>`);
    return;
  }
  const res = await fetch("/api/validate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      excel_path: $("#excelPath").value.trim(),
      records: collectRecords(),
      auto_fix: autoFix,
    }),
  });
  const data = await res.json();
  if (!data.ok) throw new Error(data.error || "校验失败");
  if (autoFix) {
    state.records = data.records;
    renderRecordsTable(state.records, state.fields);
  }
  renderValidation(data.validations);
}

function renderValidation(validations) {
  const items = [];
  validations.forEach((item, index) => {
    item.errors.forEach((error) => items.push(`<div class="notice error">记录 ${index + 1}: ${escapeHtml(error)}</div>`));
    item.warnings.forEach((warning) => items.push(`<div class="notice warn">记录 ${index + 1}: ${escapeHtml(warning)}</div>`));
  });
  if (!items.length) items.push(`<div class="notice ok">当前预览没有校验错误，可以人工确认后导入。</div>`);
  setValidation(items.join(""));
}

function setValidation(html) {
  $("#validationBox").innerHTML = html;
}

function setResult(html) {
  $("#resultBox").innerHTML = html;
}

function setInputMessage(html) {
  const box = $("#inputMessage");
  if (box) box.innerHTML = html;
}

function isDependencyError(message) {
  return /OCR|转写|tesseract|PaddleOCR|pytesseract|Whisper|ffmpeg|依赖|生产级OCR/i.test(message || "");
}

function dependencyKindFromMessage(message) {
  return /转写|Whisper|ffmpeg|音频/i.test(message || "") ? "audio" : "image";
}

function dependencyInstallPrompt(message, kind) {
  const label = kind === "audio" ? "音频转写" : "图片 OCR";
  return `
    <div class="notice error">
      <strong>${label} 环境缺失。</strong>
      <span>${escapeHtml(message)}</span>
    </div>
    <div class="dependency-action">
      <div>
        <strong>是否现在在线安装？</strong>
        <span>将自动安装所需 Python 包，并尝试通过 Homebrew 安装系统依赖。</span>
      </div>
      <button class="ghost-button install-button" type="button" data-install-deps="${kind}">是，在线安装并重试</button>
    </div>
  `;
}

async function installDependencies(kind) {
  const button = document.querySelector("[data-install-deps]");
  if (button) {
    button.disabled = true;
    button.textContent = "安装中...";
  }
  setInputMessage(`
    <div class="notice warn">
      正在在线安装${kind === "audio" ? "音频转写" : "图片 OCR"}依赖，可能需要几分钟，请勿关闭页面。
    </div>
  `);
  try {
    const res = await fetch("/api/dependencies/install", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        kind,
        install_system: true,
        heavy: false,
      }),
    });
    const data = await res.json();
    if (!data.ok) throw new Error(data.error || "依赖安装失败");
    setInputMessage(`
      <div class="notice ok">${escapeHtml(data.message || "依赖安装完成，正在重新生成。")}</div>
      <pre>${escapeHtml(data.summary || "")}</pre>
    `);
    $("#previewForm").requestSubmit();
  } catch (error) {
    setInputMessage(`
      <div class="notice error">${escapeHtml(error.message)}</div>
      <div class="dependency-action">
        <div>
          <strong>安装未完成</strong>
          <span>可检查网络、Homebrew、tesseract/ffmpeg 后重试。</span>
        </div>
        <button class="ghost-button install-button" type="button" data-install-deps="${kind}">重试在线安装</button>
      </div>
    `);
  }
}

function addEmptyRow() {
  const fields = state.fields.length ? state.fields : visibleFields(state.meta?.fields || coreFields);
  const record = Object.fromEntries(fields.map((field) => [field, ""]));
  state.records.push(record);
  renderRecordsTable(state.records, fields);
}

function removeRow(index) {
  collectRecords();
  state.records.splice(index, 1);
  renderRecordsTable(state.records, state.fields);
}

function clearRows() {
  state.records = [];
  state.sessionId = null;
  state.sources = [];
  state.lastSummary = null;
  renderRecordsTable([], state.fields);
  renderSources([]);
  renderReviewStats({ count: 0 }, [], []);
  $("#reviewSummary").textContent = "预览已清空。";
  setInputMessage("");
  setFlowStep("collect");
}

function setTarget(target) {
  state.target = target;
  $all(".segment").forEach((button) => button.classList.toggle("active", button.dataset.target === target));
  $("#localTarget").hidden = target !== "local";
  $("#cloudTarget").hidden = target !== "cloud";
  setFlowStep("target");
  updateTargetState();
}

function setProvider(provider) {
  state.docsProvider = provider;
  $("#kingsoftConfig").hidden = provider !== "kingsoft";
  $("#tencentConfig").hidden = provider !== "tencent";
  $all(".tab").forEach((item) => item.classList.toggle("active", item.dataset.doc === provider));
  toggleKingsoftTransport();
  renderDocs();
}

function toggleKingsoftTransport() {
  const transport = $("#kingsoftTransport")?.value || "kdocs_cli";
  const cliBlock = $("#kingsoftCliConfig");
  const openApiBlock = $("#kingsoftOpenApiConfig");
  if (cliBlock) cliBlock.hidden = transport !== "kdocs_cli";
  if (openApiBlock) openApiBlock.hidden = transport === "kdocs_cli";
}

function isHiddenField(input) {
  return Boolean(input.closest("[hidden]"));
}

function collectCloudConfig(provider) {
  const root = provider === "kingsoft" ? $("#kingsoftConfig") : $("#tencentConfig");
  const config = {};
  root.querySelectorAll("[data-config]").forEach((input) => {
    if (isHiddenField(input)) return;
    config[input.dataset.config] = input.value.trim();
  });
  config.preview_only = $("#previewOnly").checked;
  return config;
}

async function importRecords() {
  setResult("");
  if (!state.sessionId) {
    setResult(`<div class="notice error">请先生成待确认底稿。</div>`);
    return;
  }
  const confirmed = $("#humanConfirmed").checked;
  if (!confirmed) {
    setResult(`<div class="notice warn">需要先勾选人工确认。</div>`);
    return;
  }
  const records = collectRecords();
  const provider = $("#provider").value;
  const payload = {
    session_id: state.sessionId,
    confirmed,
    records,
    excel_path: $("#excelPath").value.trim(),
    target: state.target,
    cloud: state.target === "cloud" ? {
      provider,
      config: collectCloudConfig(provider),
    } : null,
  };
  $("#importButton").disabled = true;
  $("#importButton").textContent = "导入中...";
  try {
    const res = await fetch("/api/import", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!data.ok) throw new Error(data.error || "导入失败");
    let detail = "";
    if (data.cloud?.request) {
      detail = `<pre>${escapeHtml(JSON.stringify(data.cloud.request, null, 2))}</pre>`;
    }
    setResult(`<div class="notice ok">${escapeHtml(data.message)}</div>${detail}`);
    setFlowStep("done");
  } catch (error) {
    setResult(`<div class="notice error">${escapeHtml(error.message)}</div>`);
  } finally {
    $("#importButton").disabled = false;
    $("#importButton").textContent = "确认导入";
  }
}

async function readCloud() {
  setResult("");
  const provider = $("#provider").value;
  const payload = {
    cloud: {
      provider,
      config: collectCloudConfig(provider),
    },
  };
  $("#readCloudButton").disabled = true;
  $("#readCloudButton").textContent = "测试中...";
  try {
    const res = await fetch("/api/cloud-read", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!data.ok) throw new Error(data.error || "读取失败");
    const detail = data.cloud?.request ? `<pre>${escapeHtml(JSON.stringify(data.cloud.request, null, 2))}</pre>` : "";
    setResult(`<div class="notice ok">${escapeHtml(data.message)}</div>${detail}`);
  } catch (error) {
    setResult(`<div class="notice error">${escapeHtml(error.message)}</div>`);
  } finally {
    $("#readCloudButton").disabled = false;
    $("#readCloudButton").textContent = "读取/测试云端配置";
  }
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function bindUploadDropZone() {
  const upload = document.querySelector(".upload-card");
  const input = $("#fileInput");
  if (!upload || !input) return;

  ["dragenter", "dragover"].forEach((eventName) => {
    upload.addEventListener(eventName, (event) => {
      event.preventDefault();
      upload.classList.add("dragging");
    });
  });
  ["dragleave", "drop"].forEach((eventName) => {
    upload.addEventListener(eventName, (event) => {
      event.preventDefault();
      upload.classList.remove("dragging");
    });
  });
  upload.addEventListener("drop", (event) => {
    const files = event.dataTransfer?.files;
    if (!files || !files.length) return;
    input.files = files;
    updateFileSummary();
    setInputMessage(`<div class="notice ok">已选择 ${files.length} 个文件，点击“生成待确认底稿”开始解析。</div>`);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  loadMeta().catch((error) => {
    $("#connectionStatus").textContent = error.message;
  });
  $("#reloadMeta").addEventListener("click", loadMeta);
  $("#fileInput").addEventListener("change", updateFileSummary);
  bindUploadDropZone();
  $("#previewForm").addEventListener("submit", previewRecords);
  $("#addRow").addEventListener("click", addEmptyRow);
  $("#clearRows").addEventListener("click", clearRows);
  $("#validateRows").addEventListener("click", () => {
    validateRows(false).catch((error) => setValidation(`<div class="notice error">${escapeHtml(error.message)}</div>`));
  });
  $("#importButton").addEventListener("click", importRecords);
  $("#humanConfirmed").addEventListener("change", () => {
    setFlowStep($("#humanConfirmed").checked && state.sessionId ? "target" : (state.sessionId ? "review" : "collect"));
  });
  $("#provider").addEventListener("change", (event) => setProvider(event.target.value));
  $("#kingsoftTransport")?.addEventListener("change", () => toggleKingsoftTransport());
  toggleKingsoftTransport();
  $("#readCloudButton").addEventListener("click", readCloud);
  $all(".segment").forEach((button) => button.addEventListener("click", () => setTarget(button.dataset.target)));
  $all(".tab").forEach((button) => {
    button.addEventListener("click", () => {
      state.docsProvider = button.dataset.doc;
      $all(".tab").forEach((item) => item.classList.toggle("active", item === button));
      renderDocs();
    });
  });
  $("#recordsTable").addEventListener("click", (event) => {
    const button = event.target.closest("[data-remove]");
    if (button) removeRow(Number(button.dataset.remove));
  });
  $("#sourceTabs").addEventListener("click", (event) => {
    const button = event.target.closest("[data-source]");
    if (button) setSourceText(Number(button.dataset.source));
  });
  $("#inputMessage").addEventListener("click", (event) => {
    const button = event.target.closest("[data-install-deps]");
    if (button) installDependencies(button.dataset.installDeps);
  });
  $all(".workflow-step").forEach((button) => {
    button.addEventListener("click", () => {
      const step = button.dataset.flowStep;
      if (step === "collect") document.querySelector(".input-panel").scrollIntoView({ behavior: "smooth" });
      if (step === "review" && state.sessionId) $("#reviewPanel").scrollIntoView({ behavior: "smooth" });
      if (step === "target" && state.sessionId) document.querySelector(".target-panel").scrollIntoView({ behavior: "smooth" });
    });
  });
  setFlowStep("collect");
});
