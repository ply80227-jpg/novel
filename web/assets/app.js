const projectForm = document.querySelector("#project-form");
const loadProjectButton = document.querySelector("#load-project");
const generateOutlineButton = document.querySelector("#generate-outline");
const loadLatestOutlineButton = document.querySelector("#load-latest-outline");
const resetProjectButton = document.querySelector("#reset-project");
const loadChapterButton = document.querySelector("#load-chapter");
const generateChapterButton = document.querySelector("#generate-chapter");
const generateChapterRangeButton = document.querySelector("#generate-chapter-range");
const exportFormalChaptersButton = document.querySelector("#export-formal-chapters");
const exportFormalChaptersInlineButtons = document.querySelectorAll("[data-export-formal-chapters]");
const reviseChapterButton = document.querySelector("#revise-chapter");
const agentAdoptFormalButton = document.querySelector("#agent-adopt-formal");
const agentInitProjectButton = document.querySelector("#agent-init-project");
const agentGenerateChapterButton = document.querySelector("#agent-generate-chapter");
const agentGenerateRangeButton = document.querySelector("#agent-generate-range");
const agentRunPipelineButton = document.querySelector("#agent-run-pipeline");
const exportAgentProjectButton = document.querySelector("#export-agent-project");
const agentListFilesButton = document.querySelector("#agent-list-files");
const agentListRunsButton = document.querySelector("#agent-list-runs");
const agentResetProjectButton = document.querySelector("#agent-reset-project");
const loadModelSettingButton = document.querySelector("#load-model-setting");
const saveModelSettingButton = document.querySelector("#save-model-setting");
const testModelConnectionButton = document.querySelector("#test-model-connection");
const newModelProfileButton = document.querySelector("#new-model-profile");
const deleteModelProfileButton = document.querySelector("#delete-model-profile");
const saveRoleBindingsButton = document.querySelector("#save-role-bindings");
const agentReviseChapterButton = document.querySelector("#agent-revise-chapter");
const agentOptimizeChapterButton = document.querySelector("#agent-optimize-chapter");
const agentOptimizeRangeButton = document.querySelector("#agent-optimize-range");
const agentResumeRunButton = document.querySelector("#agent-resume-run");
const outlineGenerateTabButton = document.querySelector("#outline-generate-tab");
const outlineLoadTabButton = document.querySelector("#outline-load-tab");
const outlineReviewButton = document.querySelector("#outline-review");
const outlineReviseButton = document.querySelector("#outline-revise");
const refreshKnowledgeButton = document.querySelector("#refresh-knowledge");
const uploadKnowledgeFileButton = document.querySelector("#upload-knowledge-file");
const uploadKnowledgeFolderButton = document.querySelector("#upload-knowledge-folder");
const scanKnowledgePathButton = document.querySelector("#scan-knowledge-path");
const applyKnowledgeFilterButton = document.querySelector("#apply-knowledge-filter");
const cleanupKnowledgeLegacyButton = document.querySelector("#cleanup-knowledge-legacy");
const generateDraftButton = document.querySelector("#generate-draft");
const draftApproveButton = document.querySelector("#draft-approve");
const draftReviseButton = document.querySelector("#draft-revise");
const draftReviewPanel = document.querySelector("#draft-review-panel");
const draftReviewStatus = document.querySelector("#draft-review-status");
const draftReviewHint = document.querySelector("#draft-review-hint");
const clearOutputButton = document.querySelector("#clear-output");
const modelStatusCard = document.querySelector("#model-status-card");
const modelStatusReason = document.querySelector("#model-status-reason");

const projectIdInput = document.querySelector("#project-id");
const chapterNoInput = document.querySelector("#chapter-no");
const chapterSwitcherInput = document.querySelector("#chapter-switcher");
const chapterRangeStartInput = document.querySelector("#chapter-range-start");
const chapterRangeEndInput = document.querySelector("#chapter-range-end");
const chapterIdInput = document.querySelector("#chapter-id");
const chapterReviseFeedbackInput = document.querySelector("#chapter-revise-feedback");
const modelProfileIdInput = document.querySelector("#model-profile-id");
const modelProfileNameInput = document.querySelector("#model-profile-name");
const modelProviderInput = document.querySelector("#model-provider");
const modelNameInput = document.querySelector("#model-name");
const modelNameOptions = document.querySelector("#model-name-options");
const modelApiKeyInput = document.querySelector("#model-api-key");
const modelBaseUrlInput = document.querySelector("#model-base-url");
const modelTemperatureInput = document.querySelector("#model-temperature");
const modelMaxTokensInput = document.querySelector("#model-max-tokens");
const modelMockLlmInput = document.querySelector("#model-mock-llm");
const outlineRoleProfileInput = document.querySelector("#outline-role-profile");
const writerRoleProfileInput = document.querySelector("#writer-role-profile");
const reviewerRoleProfileInput = document.querySelector("#reviewer-role-profile");
const knowledgeFileInput = document.querySelector("#knowledge-file");
const knowledgeFolderInput = document.querySelector("#knowledge-folder");
const knowledgePathInput = document.querySelector("#knowledge-path");
const knowledgeQueryInput = document.querySelector("#knowledge-query");
const knowledgeFileTypeInput = document.querySelector("#knowledge-file-type");
const agentProjectNameInput = document.querySelector("#agent-project-name");
const agentIdeaInput = document.querySelector("#agent-idea");
const agentChapterSwitcherInput = document.querySelector("#agent-chapter-switcher");
const agentChapterNoInput = document.querySelector("#agent-chapter-no");
const agentRangeStartInput = document.querySelector("#agent-range-start");
const agentRangeEndInput = document.querySelector("#agent-range-end");
const agentReviseBaseFileInput = document.querySelector("#agent-revise-base-file");
const agentReviseReviewFileInput = document.querySelector("#agent-revise-review-file");
const agentReviseFeedbackInput = document.querySelector("#agent-revise-feedback");
const agentOptimizeRoundsInput = document.querySelector("#agent-optimize-rounds");
const agentOptimizeRetriesInput = document.querySelector("#agent-optimize-retries");
const agentOptimizeConcurrencyInput = document.querySelector("#agent-optimize-concurrency");
const agentResumeRunIdInput = document.querySelector("#agent-resume-run-id");
const agentOptimizeFeedbackInput = document.querySelector("#agent-optimize-feedback");
const readerExportTitleInput = document.querySelector("#reader-export-title");
const readerExportFormatInput = document.querySelector("#reader-export-format");
const readerExportButton = document.querySelector("#reader-export");
const readerTtsToggleButton = document.querySelector("#reader-tts-toggle");
const readerTtsStopButton = document.querySelector("#reader-tts-stop");
const chapterExportTitleInput = document.querySelector("#chapter-export-title");
const chapterExportFormatInput = document.querySelector("#chapter-export-format");
const chapterExportButton = document.querySelector("#chapter-export");
const chapterTtsToggleButton = document.querySelector("#chapter-tts-toggle");
const chapterTtsStopButton = document.querySelector("#chapter-tts-stop");
const outlineProjectIdInput = document.querySelector("#outline-project-id");
const outlineReviseFeedbackInput = document.querySelector("#outline-revise-feedback");
const tabButtons = document.querySelectorAll("[data-tab-target]");
const tabPanels = document.querySelectorAll("[data-tab-panel]");
const workflowCurrentStage = document.querySelector("#workflow-current-stage");
const workflowStageCards = document.querySelectorAll("[data-stage-card]");
const workflowStageButtons = document.querySelectorAll("[data-stage-jump]");

const statusBadge = document.querySelector("#status-badge");
const messageNode = document.querySelector("#message");
const outlineOutput = document.querySelector("#outline-output");
const projectOutput = document.querySelector("#project-output");
const chapterReader = document.querySelector("#chapter-reader");
const chapterReviewSummary = document.querySelector("#chapter-review-summary");
const agentOutput = document.querySelector("#agent-output");
const agentReader = document.querySelector("#agent-reader");
const chapterHistory = document.querySelector("#chapter-history");
const modelProfileList = document.querySelector("#model-profile-list");
const modelRoleStatusList = document.querySelector("#model-role-status-list");
const knowledgeList = document.querySelector("#knowledge-list");
const knowledgeScanList = document.querySelector("#knowledge-scan-list");
const agentFilesList = document.querySelector("#agent-files-list");
const agentLatestReview = document.querySelector("#agent-latest-review");
const agentReviewList = document.querySelector("#agent-review-list");
const projectSummary = document.querySelector("#project-summary");
const outlineSummary = document.querySelector("#outline-summary");
const chapterSummary = document.querySelector("#chapter-summary");
const agentSummary = document.querySelector("#agent-summary");
const outlineChangeSummary = document.querySelector("#outline-change-summary");
const outlineProjectContext = document.querySelector("#outline-project-context");
const projectMiniInfo = document.querySelector("#project-mini-info");
const outlineMiniInfo = document.querySelector("#outline-mini-info");
const agentMiniInfo = document.querySelector("#agent-mini-info");
const modelStatusTitle = document.querySelector("#model-status-title");
const formalReviseSection = document.querySelector("#formal-revise-section");

const STORAGE_KEY = "novel-agent-webui-state";
const REQUEST_TIMEOUT_MS = 120000;
const LONG_GENERATION_TIMEOUT_MS = 600000;
const FORMAL_CHAPTER_TIMEOUT_MS = 300000;
const AGENT_SYNC_TIMEOUT_MS = 300000;
const PROVIDER_DEFAULTS = {
  deepseek: {
    baseUrl: "https://api.deepseek.com",
    modelName: "deepseek-chat",
    models: ["deepseek-chat", "deepseek-reasoner"],
  },
  openai_compatible: {
    baseUrl: "https://api.openai.com/v1",
    modelName: "gpt-4o-mini",
    models: ["gpt-4o-mini", "gpt-4.1-mini", "gpt-4o", "o3-mini"],
  },
};
const ALLOWED_PROVIDERS = Object.keys(PROVIDER_DEFAULTS);
let modelStatus = null;
let currentOutline = null;
let modelProfilesCache = [];
let modelRoleStatusesCache = [];
let agentRunsRefreshTimer = null;
let currentReadableDocument = null;
let currentUtterance = null;
let currentAudioUrl = null;
let currentAgentChapterNo = null;
let workflowState = {
  modelReady: false,
  projectReady: false,
  outlineReady: false,
  agentReady: false,
  formalReady: false,
};
let workflowStatusRefreshTimer = null;

function setPendingOutlineRun(run) {
  if (!run) {
    localStorage.removeItem(`${STORAGE_KEY}-outline-run`);
    return;
  }
  localStorage.setItem(`${STORAGE_KEY}-outline-run`, JSON.stringify(run));
}

function getPendingOutlineRun() {
  const raw = localStorage.getItem(`${STORAGE_KEY}-outline-run`);
  if (!raw) {
    return null;
  }
  try {
    return JSON.parse(raw);
  } catch {
    localStorage.removeItem(`${STORAGE_KEY}-outline-run`);
    return null;
  }
}

function activateTab(tabName) {
  tabButtons.forEach((button) => button.classList.toggle("active", button.dataset.tabTarget === tabName));
  tabPanels.forEach((panel) => panel.classList.toggle("active", panel.dataset.tabPanel === tabName));
  localStorage.setItem(`${STORAGE_KEY}-active-tab`, tabName);
  if (tabName === "agent") {
    refreshAgentRunsIfNeeded(true);
    startAgentRunsAutoRefresh();
  } else {
    stopAgentRunsAutoRefresh();
  }
}

function showTab(tabName) {
  activateTab(tabName);
  document.querySelector(`[data-tab-target="${tabName}"]`)?.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function setWorkflowState(patch = {}) {
  workflowState = { ...workflowState, ...patch };
  renderWorkflowStages();
}

function renderWorkflowStages() {
  const stages = {
    settings: {
      done: workflowState.modelReady,
      active: !workflowState.modelReady,
      title: workflowState.modelReady ? "模型已就绪" : "待配置模型",
      desc: workflowState.modelReady ? "可执行真实生成和校验。" : "先配置真实 API Key，关闭 Mock。",
    },
    project: {
      done: workflowState.projectReady && workflowState.outlineReady,
      active: workflowState.modelReady && (!workflowState.projectReady || !workflowState.outlineReady),
      title: workflowState.projectReady ? workflowState.outlineReady ? "项目与总纲就绪" : "项目已创建" : "待创建项目",
      desc: workflowState.projectReady ? workflowState.outlineReady ? "可进入正式章节或 Agent 试写。" : "下一步生成或读取最新总纲。" : "创建正式数据库项目。",
    },
    agent: {
      done: workflowState.agentReady,
      active: workflowState.projectReady && workflowState.outlineReady && !workflowState.agentReady,
      title: workflowState.agentReady ? "Agent 试写已产出" : "待 Agent 试写",
      desc: workflowState.agentReady ? "可阅读、导出或采纳到正式章节。" : "用于低成本试章和多轮优化。",
    },
    formal: {
      done: workflowState.formalReady,
      active: workflowState.agentReady && !workflowState.formalReady,
      title: workflowState.formalReady ? "正式章节已交付" : "待正式交付",
      desc: workflowState.formalReady ? "可继续修订或批量导出。" : "采纳 Agent 稿或直接生成正式章节。",
    },
  };

  let current = "准备配置";
  if (workflowState.formalReady) current = "正式交付";
  else if (workflowState.agentReady) current = "等待采纳";
  else if (workflowState.projectReady && workflowState.outlineReady) current = "可试写/生成";
  else if (workflowState.projectReady) current = "等待总纲";
  else if (workflowState.modelReady) current = "等待项目";
  if (workflowCurrentStage) workflowCurrentStage.textContent = current;

workflowStageCards.forEach((card) => {
    const stage = stages[card.dataset.stageCard];
    if (!stage) return;
    card.classList.toggle("stage-card--done", stage.done);
    card.classList.toggle("stage-card--active", stage.active);
    card.querySelector("strong").textContent = stage.title;
    card.querySelector("p").textContent = stage.desc;
  });
}

function applyDeliveryStatus(data) {
  const stageByKey = Object.fromEntries((data.stages || []).map((stage) => [stage.key, stage]));
  setWorkflowState({
    projectReady: Boolean(stageByKey.project?.deliverables?.find((item) => item.label === "正式项目")?.ready),
    outlineReady: Boolean(stageByKey.project?.deliverables?.find((item) => item.label === "最新总纲")?.ready),
    agentReady: Boolean(stageByKey.agent?.deliverables?.[0]?.ready),
    formalReady: Boolean(stageByKey.formal?.deliverables?.[0]?.ready),
  });
  workflowStageCards.forEach((card) => {
    const stage = stageByKey[card.dataset.stageCard];
    if (!stage || stage.key === "settings") return;
    card.classList.toggle("stage-card--done", stage.status === "done");
    card.classList.toggle("stage-card--active", stage.status === "active");
    card.querySelector("strong").textContent = stage.title;
    const deliverableText = (stage.deliverables || [])
      .map((item) => {
        if (item.label === "Agent 试写") return `Agent final ${item.final_chapters || 0} 章，审查 ${item.review_logs || 0} 条`;
        if (item.label === "正式章节") return `正式章节 ${item.count || 0} 章${item.latest_chapter_no ? `，最新第 ${item.latest_chapter_no} 章` : ""}`;
        return `${item.label}${item.ready ? "已就绪" : "未就绪"}${item.version ? ` v${item.version}` : ""}`;
      })
      .join("；");
    card.querySelector("p").textContent = deliverableText || stage.title;
  });
}

async function refreshDeliveryStatus(silent = true) {
  const params = new URLSearchParams();
  if (projectIdInput.value) params.set("project_id", projectIdInput.value);
  if (agentProjectNameInput.value.trim()) params.set("agent_project_name", agentProjectNameInput.value.trim());
  if (!params.toString()) {
    renderWorkflowStages();
    return null;
  }
  try {
    const data = await request(`/api/v1/delivery/status?${params.toString()}`);
    applyDeliveryStatus(data);
    return data;
  } catch (error) {
    if (!silent) setMessage(error.message, "error");
    return null;
  }
}

function scheduleDeliveryStatusRefresh() {
  if (workflowStatusRefreshTimer) window.clearTimeout(workflowStatusRefreshTimer);
  workflowStatusRefreshTimer = window.setTimeout(() => refreshDeliveryStatus(true), 300);
}

workflowStageButtons.forEach((button) => {
  button.addEventListener("click", () => showTab(button.dataset.stageJump));
});

function saveState() {
  const state = {
    projectId: projectIdInput.value,
    chapterNo: chapterNoInput.value,
    chapterSwitcher: chapterSwitcherInput.value,
    chapterRangeStart: chapterRangeStartInput.value,
    chapterRangeEnd: chapterRangeEndInput.value,
    chapterId: chapterIdInput.value,
    chapterReviseFeedback: chapterReviseFeedbackInput.value,
    projectSummary: projectSummary.textContent,
    outlineSummary: outlineSummary.textContent,
    chapterSummary: chapterSummary.textContent,
    agentSummary: agentSummary.textContent,
    projectOutput: projectOutput.textContent,
    outlineOutput: outlineOutput.textContent,
    chapterReader: chapterReader.innerHTML,
    chapterReviewSummary: chapterReviewSummary.innerHTML,
    agentOutput: agentOutput.textContent,
    agentReader: agentReader.innerHTML,
    readerExportTitle: readerExportTitleInput.value,
    outlineChangeSummary: outlineChangeSummary.innerHTML,
    outlineProjectContext: outlineProjectContext.innerHTML,
    chapterHistory: chapterHistory.innerHTML,
    knowledgeList: knowledgeList.innerHTML,
    knowledgeScanList: knowledgeScanList.innerHTML,
    agentFilesList: agentFilesList.innerHTML,
    agentLatestReview: agentLatestReview.innerHTML,
    agentReviewList: agentReviewList.innerHTML,
    form: Object.fromEntries(new FormData(projectForm).entries()),
    modelSetting: {
      modelProfileId: modelProfileIdInput.value,
      modelProfileName: modelProfileNameInput.value,
      modelProvider: modelProviderInput.value,
      modelName: modelNameInput.value,
      modelApiKey: "",
      modelBaseUrl: modelBaseUrlInput.value,
      modelTemperature: modelTemperatureInput.value,
      modelMaxTokens: modelMaxTokensInput.value,
      modelMockLlm: modelMockLlmInput.value,
    },
    roleBindings: {
      outline: outlineRoleProfileInput.value,
      writer: writerRoleProfileInput.value,
      reviewer: reviewerRoleProfileInput.value,
    },
    knowledgePath: knowledgePathInput.value,
    knowledgeQuery: knowledgeQueryInput.value,
    knowledgeFileType: knowledgeFileTypeInput.value,
    agentProjectName: agentProjectNameInput.value,
    agentIdea: agentIdeaInput.value,
    agentChapterSwitcher: agentChapterSwitcherInput.value,
    agentChapterNo: agentChapterNoInput.value,
    agentRangeStart: agentRangeStartInput.value,
    agentRangeEnd: agentRangeEndInput.value,
    agentReviseBaseFile: agentReviseBaseFileInput.value,
    agentReviseReviewFile: agentReviseReviewFileInput.value,
    agentReviseFeedback: agentReviseFeedbackInput.value,
    agentOptimizeRounds: agentOptimizeRoundsInput.value,
    agentOptimizeRetries: agentOptimizeRetriesInput.value,
    agentOptimizeConcurrency: agentOptimizeConcurrencyInput.value,
    agentResumeRunId: agentResumeRunIdInput.value,
    agentOptimizeFeedback: agentOptimizeFeedbackInput.value,
    outlineProjectId: outlineProjectIdInput.value,
    outlineReviseFeedback: outlineReviseFeedbackInput.value,
  };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function restoreState() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) {
    return;
  }

  try {
    const state = JSON.parse(raw);
    projectIdInput.value = state.projectId || "";
    chapterNoInput.value = state.chapterNo || "1";
    chapterSwitcherInput.value = state.chapterSwitcher || "";
    chapterRangeStartInput.value = state.chapterRangeStart || "1";
    chapterRangeEndInput.value = state.chapterRangeEnd || "3";
    chapterIdInput.value = state.chapterId || "";
    chapterReviseFeedbackInput.value = state.chapterReviseFeedback || "";
    projectSummary.textContent = state.projectSummary || "未创建";
    outlineSummary.textContent = state.outlineSummary || "未生成";
    chapterSummary.textContent = state.chapterSummary || "未生成";
    agentSummary.textContent = state.agentSummary || "未生成";
    projectOutput.textContent = state.projectOutput || "等待操作...";
    outlineOutput.textContent = state.outlineOutput || "等待操作...";
    chapterReader.innerHTML = state.chapterReader || "生成或读取章节后，将在这里显示更适合阅读的正文视图。";
    chapterReviewSummary.innerHTML = state.chapterReviewSummary || "生成或读取章节后，这里显示 AI 校验建议。";
    agentOutput.textContent = state.agentOutput || "等待操作...";
    agentOutput.hidden = true;
    agentReader.innerHTML = state.agentReader || "生成 Agent 章节后，将在这里显示最终正文。";
    readerExportTitleInput.value = state.readerExportTitle || "";
    outlineChangeSummary.innerHTML = state.outlineChangeSummary || "根据要求调整总纲后，这里显示变更摘要。";
    outlineProjectContext.innerHTML = state.outlineProjectContext || "当前总纲项目：未选择。创建或读取项目后会自动同步。";
    chapterHistory.innerHTML = state.chapterHistory || "读取项目后，可查看最近章节记录。";
    knowledgeList.innerHTML = state.knowledgeList || "点击“刷新知识库”后显示已录入小说。";
    knowledgeScanList.innerHTML = state.knowledgeScanList || "扫描文件夹或路径后，这里会列出可导入的小说文件。";
    agentFilesList.innerHTML = state.agentFilesList || "初始化 Agent 项目后，这里会显示目录文件。";
    agentLatestReview.innerHTML = state.agentLatestReview || "生成或读取 Agent 章节后，这里显示最新审查结果。";
    agentReviewList.innerHTML = state.agentReviewList || "生成 Agent 章节后，这里会显示每轮修订原因。";
    modelProfileList.innerHTML = "正在刷新模型配置...";
    knowledgePathInput.value = state.knowledgePath || "";
    knowledgeQueryInput.value = state.knowledgeQuery || "";
    knowledgeFileTypeInput.value = state.knowledgeFileType || "";
    agentProjectNameInput.value = state.agentProjectName || "night-patrol-demo";
    agentIdeaInput.value = state.agentIdea || "";
    agentChapterSwitcherInput.value = state.agentChapterSwitcher || "";
    agentChapterNoInput.value = state.agentChapterNo || "1";
    agentRangeStartInput.value = state.agentRangeStart || "1";
    agentRangeEndInput.value = state.agentRangeEnd || "3";
    agentReviseBaseFileInput.value = state.agentReviseBaseFile || "";
    agentReviseReviewFileInput.value = state.agentReviseReviewFile || "";
    agentReviseFeedbackInput.value = state.agentReviseFeedback || "";
    agentOptimizeRoundsInput.value = state.agentOptimizeRounds || "3";
    agentOptimizeRetriesInput.value = state.agentOptimizeRetries || "1";
    agentOptimizeConcurrencyInput.value = state.agentOptimizeConcurrency || "2";
    agentResumeRunIdInput.value = state.agentResumeRunId || "";
    agentOptimizeFeedbackInput.value = state.agentOptimizeFeedback || "";
    outlineProjectIdInput.value = state.outlineProjectId || "";
    outlineReviseFeedbackInput.value = state.outlineReviseFeedback || "";
    outlineRoleProfileInput.value = state.roleBindings?.outline || "";
    writerRoleProfileInput.value = state.roleBindings?.writer || "";
    reviewerRoleProfileInput.value = state.roleBindings?.reviewer || "";

    if (state.modelSetting) {
      modelProfileIdInput.value = state.modelSetting.modelProfileId || "";
      modelProfileNameInput.value = state.modelSetting.modelProfileName || "Default DeepSeek";
      modelProviderInput.value = state.modelSetting.modelProvider || "deepseek";
      modelNameInput.value = state.modelSetting.modelName || "deepseek-chat";
      modelBaseUrlInput.value = state.modelSetting.modelBaseUrl || "https://api.deepseek.com";
      modelTemperatureInput.value = state.modelSetting.modelTemperature || "0.7";
      modelMaxTokensInput.value = state.modelSetting.modelMaxTokens || "3000";
      modelMockLlmInput.value = state.modelSetting.modelMockLlm || "false";
      modelApiKeyInput.value = "";
    }

    if (state.form) {
      for (const [name, value] of Object.entries(state.form)) {
        const field = projectForm.elements.namedItem(name);
        if (field) {
          field.value = value;
        }
      }
    }

    if (state.projectId || state.outlineOutput !== "等待操作..." || (state.chapterReader && state.chapterReader !== "生成或读取章节后，将在这里显示更适合阅读的正文视图。")) {
      setStatus("已恢复");
      messageNode.textContent = "已从本地恢复上次操作状态。";
    }
  } catch {
    localStorage.removeItem(STORAGE_KEY);
  }
}

function resetState() {
  localStorage.removeItem(STORAGE_KEY);
}

function setBusy(disabled) {
  [
    loadProjectButton,
    generateOutlineButton,
    loadLatestOutlineButton,
    resetProjectButton,
    loadChapterButton,
    generateChapterButton,
    generateChapterRangeButton,
    exportFormalChaptersButton,
    reviseChapterButton,
    generateDraftButton,
    draftApproveButton,
    draftReviseButton,
    agentAdoptFormalButton,
    chapterSwitcherInput,
    agentInitProjectButton,
    agentGenerateChapterButton,
    agentGenerateRangeButton,
    agentRunPipelineButton,
    exportAgentProjectButton,
    agentListFilesButton,
    agentListRunsButton,
    agentResetProjectButton,
    loadModelSettingButton,
    saveModelSettingButton,
    testModelConnectionButton,
    newModelProfileButton,
    deleteModelProfileButton,
    saveRoleBindingsButton,
    agentReviseChapterButton,
    agentOptimizeChapterButton,
    agentOptimizeRangeButton,
    agentResumeRunButton,
    outlineGenerateTabButton,
    outlineLoadTabButton,
    outlineReviewButton,
    outlineReviseButton,
    refreshKnowledgeButton,
    uploadKnowledgeFileButton,
    uploadKnowledgeFolderButton,
    scanKnowledgePathButton,
    applyKnowledgeFilterButton,
    cleanupKnowledgeLegacyButton,
    clearOutputButton,
    ...projectForm.querySelectorAll("button, input, textarea"),
    modelProfileIdInput,
    modelProfileNameInput,
    modelProviderInput,
    modelNameInput,
    modelApiKeyInput,
    modelBaseUrlInput,
    modelTemperatureInput,
    modelMaxTokensInput,
    modelMockLlmInput,
    chapterRangeStartInput,
    chapterRangeEndInput,
    chapterReviseFeedbackInput,
    outlineRoleProfileInput,
    writerRoleProfileInput,
    reviewerRoleProfileInput,
    knowledgeFileInput,
    knowledgeFolderInput,
    knowledgePathInput,
    knowledgeQueryInput,
    knowledgeFileTypeInput,
    agentChapterSwitcherInput,
    agentReviseBaseFileInput,
    agentReviseReviewFileInput,
    agentReviseFeedbackInput,
    agentOptimizeRoundsInput,
    agentOptimizeRetriesInput,
    agentOptimizeConcurrencyInput,
    agentResumeRunIdInput,
    agentOptimizeFeedbackInput,
    readerExportTitleInput,
    readerExportFormatInput,
    agentRangeStartInput,
    agentRangeEndInput,
    outlineProjectIdInput,
    outlineReviseFeedbackInput,
  ].forEach((node) => {
    if (node) node.disabled = disabled;
  });
  if (!disabled) {
    updateGenerateGuards();
    agentGenerateRangeButton.disabled = false;
  }
}

function setStatus(text, mode = "idle") {
  statusBadge.textContent = text;
  messageNode.className = "message";
  if (mode === "error") {
    messageNode.classList.add("error");
  }
  if (mode === "success") {
    messageNode.classList.add("success");
  }
}

function setMessage(text, mode = "idle") {
  messageNode.textContent = text;
  setStatus(mode === "error" ? "失败" : mode === "success" ? "完成" : "处理中", mode);
}

function canGenerate() {
  return Boolean(modelStatus?.ready && !modelStatus?.mock_llm);
}

function roleStatus(role) {
  return modelRoleStatusesCache.find((item) => item.role === role);
}

function canGenerateWithRoles(roles) {
  return roles.every((role) => {
    const status = roleStatus(role) || modelStatus;
    return Boolean(status?.ready && !status?.mock_llm);
  });
}

function updateModelStatusCard(status) {
  modelStatus = status;
  modelStatusCard.className = "model-status-card";
  if (!status) {
    modelStatusCard.classList.add("model-status-card--unknown");
    modelStatusTitle.textContent = "检查中";
    modelStatusReason.textContent = "正在读取当前模型配置...";
    updateGenerateGuards();
    return;
  }

  if (status.ready && status.mock_llm) {
    modelStatusCard.classList.add("model-status-card--mock");
    modelStatusTitle.textContent = `Mock 演示 · ${status.profile_name || status.model_name || "未指定模型"}`;
  } else if (status.ready) {
    modelStatusCard.classList.add("model-status-card--ready");
    modelStatusTitle.textContent = `已就绪 · ${status.profile_name || status.model_name || "未指定模型"}`;
  } else {
    modelStatusCard.classList.add("model-status-card--error");
    modelStatusTitle.textContent = status.profile_name ? `未配置 · ${status.profile_name}` : "未配置";
  }
  const modelInfo = status.model_name ? `模型：${status.model_name}` : "";
  const mockWarning = status.mock_llm ? "Mock 只用于界面/连接演示，不能执行真实总纲或章节生成。" : "";
  modelStatusReason.textContent = [status.reason, mockWarning, modelInfo].filter(Boolean).join(" · ");
  setWorkflowState({ modelReady: Boolean(status.ready && !status.mock_llm) });
  updateGenerateGuards();
}

function renderRoleProfileOptions(bindings = {}) {
  const selects = [outlineRoleProfileInput, writerRoleProfileInput, reviewerRoleProfileInput];
  selects.forEach((select) => {
    const current = String(bindings[select.dataset.role] || select.value || "");
    select.innerHTML = `<option value="">使用当前激活模型</option>${modelProfilesCache
      .map((profile) => `<option value="${profile.id}">${escapeHtml(profile.name)} · ${escapeHtml(profile.model_name)}</option>`)
      .join("")}`;
    select.value = current;
  });
}

function renderRoleStatuses(roles = []) {
  modelRoleStatusesCache = roles;
  if (!roles.length) {
    modelRoleStatusList.className = "history-empty";
    modelRoleStatusList.textContent = "刷新配置后显示总纲、写作和审查分别使用的模型。";
    updateGenerateGuards();
    return;
  }
  modelRoleStatusList.className = "history-list";
  modelRoleStatusList.innerHTML = roles
    .map(
      (role) => `
        <div class="knowledge-item">
          <span class="history-item-title">${escapeHtml(role.role_label || role.role || "默认 Agent")} · ${role.ready ? "已就绪" : "未就绪"}</span>
          <span class="history-item-meta">${escapeHtml(role.profile_name || "当前激活模型")} · ${escapeHtml(role.provider || "-")} · ${escapeHtml(role.model_name || "未指定模型")}</span>
          <span class="history-item-meta">${escapeHtml(role.reason || "")}</span>
        </div>
      `,
    )
    .join("");
  updateGenerateGuards();
}

function updateGenerateGuards() {
  const disabled = !canGenerate();
  [generateOutlineButton, generateChapterButton, generateChapterRangeButton, generateDraftButton].forEach((button) => {
    button.disabled = disabled;
    button.title = canGenerate() ? "" : modelStatus?.mock_llm ? "Mock 演示模式不能真实生成，请关闭 Mock 并配置 API Key。" : modelStatus?.reason || "点击时会重新检查模型配置";
  });

  const agentInitDisabled = !canGenerateWithRoles(["outline"]);
  agentInitProjectButton.disabled = agentInitDisabled;
  agentInitProjectButton.title = agentInitDisabled ? roleStatus("outline")?.reason || modelStatus?.reason || "总纲 Agent 模型未配置" : "";

  const agentChapterDisabled = !canGenerateWithRoles(["writer", "reviewer"]);
  [agentGenerateChapterButton, agentReviseChapterButton, agentOptimizeChapterButton, agentOptimizeRangeButton, agentResumeRunButton].forEach((button) => {
    button.disabled = agentChapterDisabled;
    button.title = agentChapterDisabled ? "写作/重构 Agent 或审查 Agent 模型未配置，或仍处于 Mock 模式。" : "";
  });
  agentGenerateRangeButton.disabled = false;
  agentGenerateRangeButton.title = "批量生成会由后端检查模型配置，并在缺少项目文件时自动初始化。";
}

function resolveProjectId() {
  return Number(outlineProjectIdInput.value || projectIdInput.value);
}

function isRealApiKey(value) {
  const normalized = String(value || "").trim().toLowerCase();
  return Boolean(normalized) && !["your_api_key", "your-api-key", "change_me", "changeme"].includes(normalized);
}

function statusFromProfile(profile) {
  if (!profile) {
    return { ready: false, mode: "real", reason: "没有可用的模型配置。", mock_llm: false, has_api_key: false };
  }
  const hasApiKey = Boolean(profile.has_api_key) && isRealApiKey(profile.api_key_masked || "configured-key");
  const ready = Boolean(profile.mock_llm) || (hasApiKey && Boolean(profile.base_url) && Boolean(profile.model_name));
  let reason = "模型配置可用于生成。";
  if (profile.mock_llm) {
    reason = "Mock LLM enabled.";
  } else if (!hasApiKey) {
    reason = "API Key 未配置。请先填写真实 API Key，或明确启用 Mock 模式。";
  } else if (!profile.base_url) {
    reason = "Base URL 未配置。";
  } else if (!profile.model_name) {
    reason = "模型名称未配置。";
  }
  return {
    ready,
    mode: profile.mock_llm ? "mock" : "real",
    reason,
    provider: profile.provider,
    model_name: profile.model_name,
    base_url: profile.base_url,
    mock_llm: Boolean(profile.mock_llm),
    has_api_key: hasApiKey,
    profile_id: profile.id,
    profile_name: profile.name,
  };
}

async function guardGeneration() {
  const status = await fetchModelStatus(true);
  if (status?.ready && !status?.mock_llm) {
    return true;
  }
  if (status?.mock_llm) {
    setMessage("当前模型处于 Mock 演示模式，不能执行真实生成。请在设置中关闭 Mock 并配置真实 API Key。", "error");
    return false;
  }
  setMessage(status?.reason || modelStatus?.reason || "模型未配置：请先配置 API Key，或明确启用 Mock 模式。", "error");
  return false;
}

async function guardAgentGeneration(roles) {
  await Promise.all([fetchModelStatus(true), fetchRoleBindings(true)]);
  const blocked = roles
    .map((role) => roleStatus(role) || modelStatus)
    .find((status) => !status?.ready || status?.mock_llm);
  if (!blocked) {
    return true;
  }
  if (blocked.mock_llm) {
    setMessage(`${blocked.role_label || "Agent"} 处于 Mock 演示模式，不能执行真实生成。请在设置中关闭 Mock 并配置真实 API Key。`, "error");
    return false;
  }
  setMessage(blocked.reason || "Agent 职责模型未配置：请先配置写作/审查模型。", "error");
  return false;
}

function pretty(data) {
  return typeof data === "string" ? data : JSON.stringify(data, null, 2);
}

function formatRunTimestamp(value) {
  if (!value) {
    return "-";
  }
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return String(value);
  }
  return date.toLocaleString("zh-CN", {
    hour12: false,
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

function agentRunStatusMeta(run) {
  if (run?.status === "running") {
    return { label: "运行中", detail: "后台任务仍在执行" };
  }
  if (run?.status === "completed" || run?.status === "succeeded") {
    return { label: "已完成", detail: "任务已完成并写回结果" };
  }
  if (run?.status === "partial") {
    return { label: "部分完成", detail: "部分章节成功，部分章节失败" };
  }
  if (run?.status === "failed" && run?.is_stale) {
    return { label: "已中断", detail: "后台任务心跳已丢失，通常意味着服务重启或进程退出" };
  }
  if (run?.status === "failed") {
    return { label: "失败", detail: "任务执行失败并已停止" };
  }
  return { label: run?.status || "未知", detail: "状态未知" };
}

function agentRunHeartbeatText(run) {
  if (!run?.last_heartbeat_at && !run?.heartbeat_at) {
    return "最近心跳：-";
  }
  return `最近心跳：${formatRunTimestamp(run.last_heartbeat_at || run.heartbeat_at)}`;
}

function formatApiError(data, fallback) {
  const detail = data?.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        const location = Array.isArray(item.loc) ? item.loc.filter((part) => part !== "body").join(".") : "";
        return [location, item.msg].filter(Boolean).join(": ");
      })
      .join("；");
  }
  if (detail && typeof detail === "object") {
    return detail.message || JSON.stringify(detail);
  }
  return fallback;
}

function formatNetworkError(error) {
  if (error?.name === "AbortError") {
    return "请求超时。长任务已提交时可稍后刷新运行记录；普通请求请检查服务或网络后重试。";
  }
  if (error instanceof TypeError) {
    return "无法连接后端服务。请确认 uvicorn 正在运行，并刷新页面重试。";
  }
  return error?.message || "请求失败。";
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function cleanModelText(value) {
  return String(value || "")
    .replace(/[\u0000-\u001f\u007f\u200b\u200c\u200d\ufeff]/g, "")
    .trim();
}

function cleanProvider(value) {
  const provider = cleanModelText(value);
  return ALLOWED_PROVIDERS.includes(provider) ? provider : "deepseek";
}

function syncOutlineProjectContext(project) {
  if (!project) {
    outlineProjectContext.textContent = "当前总纲项目：未选择。创建或读取项目后会自动同步。";
    return;
  }
  projectIdInput.value = project.id;
  outlineProjectIdInput.value = project.id;
  setWorkflowState({ projectReady: true });
  outlineProjectContext.innerHTML = `当前总纲项目：<strong>${escapeHtml(project.id)} · ${escapeHtml(project.title)}</strong><br />类型：${escapeHtml(project.genre)} · 读者：${escapeHtml(project.target_audience)}<br />风格：${escapeHtml(project.style_prompt)}<br />卖点：${escapeHtml(project.core_selling_points)}`;
}

function renderReader(chapter) {
  setReadableDocument({
    title: chapter.title,
    content: chapter.content || "",
    kind: "正式章节",
    filename: `formal-chapter-${String(chapter.chapter_no).padStart(3, "0")}`,
  });
  if (chapterExportTitleInput && !chapterExportTitleInput.value.trim()) {
    chapterExportTitleInput.value = chapter.title || "";
  }
  chapterReader.className = "reader";
  chapterReader.innerHTML = `
    <div class="reader-meta">
      <span class="reader-chip">章节 ID ${chapter.id}</span>
      <span class="reader-chip">第 ${chapter.chapter_no} 章</span>
      <span class="reader-chip">质量 ${chapter.quality_score}</span>
      <span class="reader-chip">对齐 ${chapter.goal_score}</span>
    </div>
    <h3>${escapeHtml(chapter.title)}</h3>
    <p class="reader-summary">${escapeHtml(chapter.summary || "暂无摘要")}</p>
    <div class="reader-content">${escapeHtml(chapter.content || "")}</div>
  `;
}

function renderChapterReview(chapter) {
  const review = chapter?.chapter_plan_json?.chapter_review;
  if (!review) {
    chapterReviewSummary.className = "history-empty";
    chapterReviewSummary.textContent = "当前章节没有 AI 校验建议。";
    return;
  }
  const dimensions = review.dimensions || {};
  chapterReviewSummary.className = "history-list review-summary-list";
  chapterReviewSummary.innerHTML = `
    <div class="knowledge-item review-card-strong">
      <span class="history-item-title">AI 审查 · 分数 ${escapeHtml(review.score ?? "-")} · ${review.pass ? "通过" : "需优化"}</span>
      <span class="history-item-meta">一致性：${dimensions.consistency_pass ? "通过" : "未通过"} · 质量 ${escapeHtml(dimensions.quality_score ?? chapter.quality_score ?? "-")} · 目标 ${escapeHtml(dimensions.goal_score ?? chapter.goal_score ?? "-")}</span>
      <span class="history-item-meta">自动重写：${review.rewrite_happened ? "已触发" : "未触发"}</span>
      <span class="history-item-meta">问题：${escapeHtml(formatReviewItems(review.issues))}</span>
      <span class="history-item-meta">建议：${escapeHtml(formatReviewItems(review.suggestions))}</span>
      <span class="history-item-meta">修订重点：${escapeHtml(formatReviewItems(review.revision_focus))}</span>
    </div>
  `;
}

function renderAgentReader(content, chapterNo) {
  renderAgentReaderWithStatus(content, chapterNo, null);
}

function setReadableDocument({ title, content, kind = "Agent 文档", filename = "agent-document" }) {
  currentReadableDocument = {
    title: String(title || "未命名文档").trim() || "未命名文档",
    content: String(content || "").trim(),
    kind,
    filename: slugifyFilename(filename || title || "agent-document"),
  };
  if (!readerExportTitleInput.value.trim()) {
    readerExportTitleInput.value = currentReadableDocument.title;
  }
}

function slugifyFilename(value) {
  const slug = String(value || "agent-document")
    .trim()
    .replace(/[\\/:*?"<>|]+/g, "-")
    .replace(/\s+/g, "-")
    .replace(/-+/g, "-")
    .slice(0, 80);
  return slug || "agent-document";
}

function buildReadableExport(format) {
  if (!currentReadableDocument?.content) {
    throw new Error("当前没有可导出的阅读内容。请先打开章节或预览文件。");
  }
  const title = readerExportTitleInput.value.trim() || currentReadableDocument.title;
  const content = currentReadableDocument.content.trim();
  if (format === "text") {
    return { content: `${title}\n\n${content}\n`, extension: "txt", mime: "text/plain;charset=utf-8" };
  }
  return { content: `# ${title}\n\n${content}\n`, extension: "md", mime: "text/markdown;charset=utf-8" };
}

function downloadTextFile(filename, content, mime) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

function downloadUrl(url) {
  const link = document.createElement("a");
  link.href = url;
  document.body.appendChild(link);
  link.click();
  link.remove();
}

function getReadableTextForSpeech() {
  if (!currentReadableDocument?.content) {
    throw new Error("当前没有可朗读的内容。请先打开章节或预览文件。");
  }
  const title = readerExportTitleInput.value.trim() || currentReadableDocument.title;
  return `${title}\n\n${currentReadableDocument.content}`.replace(/[#>*_`\-[\]()]/g, " ");
}

let currentAudio = null;

function clearCurrentAudio() {
  if (currentAudio) {
    currentAudio.pause();
    currentAudio.src = "";
    currentAudio = null;
  }
  if (currentAudioUrl) {
    URL.revokeObjectURL(currentAudioUrl);
    currentAudioUrl = null;
  }
}

function isAutoplayBlockedError(error) {
  const message = String(error?.message || "");
  return error?.name === "NotAllowedError"
    || /not allowed by the user agent/i.test(message)
    || /user denied permission/i.test(message)
    || /gesture/i.test(message);
}

function _setTtsButtonState(label) {
  if (readerTtsToggleButton) readerTtsToggleButton.textContent = label;
  if (chapterTtsToggleButton) chapterTtsToggleButton.textContent = label;
}

function stopTts() {
  clearCurrentAudio();
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  currentUtterance = null;
  _setTtsButtonState("朗读");
}

async function toggleTts() {
  if (currentAudio && !currentAudio.paused) {
    currentAudio.pause();
    _setTtsButtonState("继续");
    return;
  }
  if (currentAudio && currentAudio.paused) {
    try {
      await currentAudio.play();
      _setTtsButtonState("暂停");
    } catch (error) {
      if (isAutoplayBlockedError(error)) {
        _setTtsButtonState("继续");
        setMessage("语音已准备好，但当前浏览器阻止了自动播放。请再次点击“继续”。");
        return;
      }
      clearCurrentAudio();
      _setTtsButtonState("朗读");
      setMessage(`TTS 失败: ${error.message}`, "error");
    }
    return;
  }
  try {
    const text = getReadableTextForSpeech();
    if (!text) return;
    _setTtsButtonState("生成中...");
    const response = await fetch("/api/v1/tts/synthesize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: text.slice(0, 50000) }),
    });
    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `TTS 请求失败: ${response.status}`);
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const audio = new Audio(url);
    audio.preload = "auto";
    clearCurrentAudio();
    currentAudio = audio;
    currentAudioUrl = url;
    audio.onended = () => stopTts();
    audio.onerror = () => stopTts();
    try {
      await audio.play();
    } catch (error) {
      if (isAutoplayBlockedError(error)) {
        _setTtsButtonState("继续");
        setMessage("TTS 音频已生成，但当前浏览器阻止了自动播放。请再次点击“继续”开始播放。");
        return;
      }
      throw error;
    }
    _setTtsButtonState("暂停");
    setMessage("开始朗读当前阅读内容（edge-tts）。", "success");
  } catch (error) {
    clearCurrentAudio();
    _setTtsButtonState("朗读");
    setMessage(`TTS 失败: ${error.message}`, "error");
  }
}

function agentFinalStatus(status) {
  if (status === true) {
    return { label: "已过审", detail: "当前 final 稿已达到发布门槛" };
  }
  if (status === false) {
    return { label: "候选稿", detail: "当前 final 稿已产出，但最近一次审查仍建议继续修订" };
  }
  return { label: "状态未知", detail: "当前未获得明确审查状态" };
}

function renderAgentReaderWithStatus(content, chapterNo, finalReady) {
  const rawContent = String(content || "");
  const titleMatch = rawContent.match(/^#\s+(.+)$/m);
  const title = titleMatch ? titleMatch[1] : `Agent 第 ${chapterNo} 章`;
  const body = rawContent.replace(/^#\s+.+\n+/, "").trim();
  const status = agentFinalStatus(finalReady);
  currentAgentChapterNo = Number(chapterNo) || null;
  setReadableDocument({
    title,
    content: body || rawContent,
    kind: "Agent 章节",
    filename: `agent-chapter-${String(chapterNo).padStart(3, "0")}`,
  });
  agentReader.className = "reader";
  agentReader.innerHTML = `
    <div class="reader-meta">
      <span class="reader-chip">Agent 章节</span>
      <span class="reader-chip">第 ${chapterNo} 章</span>
      <span class="reader-chip">${escapeHtml(status.label)}</span>
    </div>
    <h3>${escapeHtml(title)}</h3>
    <div class="history-item-meta">${escapeHtml(status.detail)}</div>
    <div class="reader-summary">如果这版试写满意，可点击上方“采纳到正式章节”。采纳后会重新走正式校验链路，不会直接绕过质量检查。</div>
    <div class="reader-content">${escapeHtml(body || rawContent)}</div>
  `;
  agentOutput.hidden = true;
}

function renderAgentPreview(title, content, kind = "Agent 文件") {
  setReadableDocument({ title, content, kind, filename: title });
  agentReader.className = "reader";
  agentReader.innerHTML = `
    <div class="reader-meta">
      <span class="reader-chip">${escapeHtml(kind)}</span>
    </div>
    <h3>${escapeHtml(title)}</h3>
    <div class="reader-content">${escapeHtml(content || "")}</div>
  `;
  agentOutput.hidden = true;
}

function renderAgentOperationSummary(title, lines, kind = "运行状态") {
  agentReader.className = "reader";
  agentReader.innerHTML = `
    <div class="reader-meta">
      <span class="reader-chip">${escapeHtml(kind)}</span>
    </div>
    <h3>${escapeHtml(title)}</h3>
    <div class="reader-summary">${lines.map((line) => escapeHtml(line)).join("<br />")}</div>
  `;
  agentOutput.hidden = true;
}

function renderOutlineChangeSummary(outline) {
  const changes = outline?.outline_json?.change_summary || [];
  const review = outline?.outline_json?.outline_review || null;
  const suggestions = outline?.outline_json?.review_suggestions || review?.suggestions || [];
  const issues = review?.issues || [];
  const focus = review?.revision_focus || [];
  const blocks = [];

  if (review) {
    blocks.push(`
      <div class="knowledge-item review-card-strong">
        <span class="history-item-title">AI 审查 · 分数 ${escapeHtml(review.score ?? "-")} · ${review.pass ? "通过" : "需优化"}</span>
        <span class="history-item-meta">问题：${escapeHtml(formatReviewItems(issues))}</span>
        <span class="history-item-meta">建议：${escapeHtml(formatReviewItems(suggestions))}</span>
        <span class="history-item-meta">修订重点：${escapeHtml(formatReviewItems(focus))}</span>
      </div>
    `);
  }

  if (Array.isArray(changes) && changes.length) {
    blocks.push(...changes.map((item) => `<div class="knowledge-item"><span class="history-item-meta">变更：${escapeHtml(item)}</span></div>`));
  }

  if (!blocks.length) {
    outlineChangeSummary.className = "history-empty";
    outlineChangeSummary.textContent = "当前总纲还没有 AI 审查建议。点击“AI 审查当前总纲”补充审查结果。";
    return;
  }
  outlineChangeSummary.className = "history-list";
  outlineChangeSummary.innerHTML = blocks.join("");
}

function resetReader() {
  chapterReader.className = "reader-empty";
  chapterReader.textContent = "生成或读取章节后，将在这里显示更适合阅读的正文视图。";
  chapterReviewSummary.className = "history-empty";
  chapterReviewSummary.textContent = "生成或读取章节后，这里显示 AI 校验建议。";
}

function updateSidebarProjectInfo(projectData) {
  if (!projectMiniInfo) return;
  if (!projectData) {
    projectMiniInfo.textContent = "未选择项目";
    return;
  }
  const title = projectData.title || projectData.name || "";
  const genre = projectData.genre || "";
  projectMiniInfo.textContent = title ? `ID ${projectData.id || "?"} · ${title}${genre ? " · " + genre : ""}` : `ID ${projectData.id || "?"}`;
}

function updateSidebarOutlineInfo(outlineData) {
  if (!outlineMiniInfo) return;
  if (!outlineData) {
    outlineMiniInfo.textContent = "未生成";
    return;
  }
  const title = outlineData.title || "";
  const acts = outlineData.acts?.length || outlineData.act_count || 0;
  const chapters = outlineData.chapter_count || outlineData.total_chapters || 0;
  outlineMiniInfo.textContent = title
    ? `${title}${acts ? " · " + acts + " 幕" : ""}${chapters ? " · " + chapters + " 章计划" : ""}`
    : "已生成";
}

function updateSidebarChapterInfo(chapterData) {
  if (!chapterData) return;
  const no = chapterData.chapter_no || "?";
  const title = chapterData.title || "未命名";
  if (agentMiniInfo) agentMiniInfo.textContent = `最新第 ${no} 章 · ${title}`;
}

function updateSidebarAgentInfo(statusData) {
  if (!agentMiniInfo) return;
  if (!statusData) {
    agentMiniInfo.textContent = "未启动";
    return;
  }
  const name = statusData.project_name || statusData.name || "";
  const phase = statusData.phase || statusData.status || "";
  agentMiniInfo.textContent = name ? `${name}${phase ? " · " + phase : ""}` : "已初始化";
}

function renderChapterSwitcher(chapters) {
  if (!chapters.length) {
    chapterSwitcherInput.innerHTML = `<option value="">当前项目还没有章节</option>`;
    chapterSwitcherInput.value = "";
    return;
  }
  const currentValue = chapterSwitcherInput.value || (chapterIdInput.value ? String(chapterIdInput.value) : "");
  chapterSwitcherInput.innerHTML = `<option value="">选择章节快速切换</option>${chapters
    .map((chapter) => `<option value="${chapter.id}">第 ${escapeHtml(chapter.chapter_no)} 章 · ${escapeHtml(chapter.title || "未命名")} · ID ${escapeHtml(chapter.id)}</option>`)
    .join("")}`;
  chapterSwitcherInput.value = chapters.some((chapter) => String(chapter.id) === String(currentValue)) ? String(currentValue) : "";
}

function renderHistory(chapters) {
  if (!chapters.length) {
    renderChapterSwitcher([]);
    chapterHistory.className = "history-empty";
    chapterHistory.textContent = "当前项目还没有章节记录。";
    return;
  }

  renderChapterSwitcher(chapters);
  chapterHistory.className = "history-list";
  chapterHistory.innerHTML = chapters
    .map(
      (chapter) => `
        <button type="button" class="history-item" data-chapter-id="${chapter.id}">
          <span class="history-item-title">第 ${chapter.chapter_no} 章 · ${escapeHtml(chapter.title)}</span>
          <span class="history-item-meta">章节 ID ${chapter.id} · 质量 ${chapter.quality_score} · 对齐 ${chapter.goal_score}</span>
        </button>
      `,
    )
    .join("");
}

function renderKnowledgeList(records) {
  if (!records.length) {
    knowledgeList.className = "history-empty";
    knowledgeList.textContent = "知识库中还没有小说记录。";
    return;
  }

  knowledgeList.className = "history-list";
  knowledgeList.innerHTML = records
    .map(
      (record) => `
        <div class="knowledge-item">
          <span class="history-item-title">${escapeHtml(record.title)}</span>
          <span class="history-item-meta">ID ${record.id} · ${escapeHtml(record.genre)} · ${escapeHtml(record.source)}</span>
          <span class="history-item-meta">${escapeHtml(record.synopsis || "无摘要")}</span>
          <button type="button" class="ghost history-item-meta knowledge-delete" data-knowledge-id="${record.id}">删除</button>
        </div>
      `,
    )
    .join("");
}

function renderKnowledgeScanList(records) {
  if (!records.length) {
    knowledgeScanList.className = "history-empty";
    knowledgeScanList.textContent = "没有发现可导入的小说文件。";
    return;
  }

  knowledgeScanList.className = "history-list";
  knowledgeScanList.innerHTML = records
    .map(
      (record) => `
        <div class="knowledge-item">
          <span class="history-item-title">${escapeHtml(record.name)}</span>
          <span class="history-item-meta">${escapeHtml(record.file_type)} · ${record.size_bytes} bytes</span>
          <span class="history-item-meta">${escapeHtml(record.path)}</span>
        </div>
      `,
    )
    .join("");
}

function renderAgentFiles(files) {
  if (!files.length) {
    renderAgentChapterSwitcher([]);
    agentFilesList.className = "history-empty";
    agentFilesList.textContent = "当前 Agent 项目还没有文件。";
    return;
  }

  renderAgentChapterSwitcher(files);

  const groups = [
    { title: "项目设定", note: "创意、故事圣经、人物、风格和总纲", files: files.filter(isAgentProjectDoc) },
    { title: "章节版本", note: "draft/rev/user_rev/final，可作为下一轮修订基准", files: files.filter((file) => file.startsWith("chapters/")) },
    { title: "审查记录", note: "review json，可作为下一轮修订参考", files: files.filter((file) => file.startsWith("review_logs/")) },
    { title: "其他文件", note: "未归类产物", files: files.filter((file) => !isAgentProjectDoc(file) && !file.startsWith("chapters/") && !file.startsWith("review_logs/")) },
  ].filter((group) => group.files.length);

  agentFilesList.className = "artifact-list";
  agentFilesList.innerHTML = groups
    .map((group) => {
      return `
        <section class="artifact-group">
          <div class="artifact-group-head">
            <span class="history-item-title">${escapeHtml(group.title)}</span>
            <span class="history-item-meta">${escapeHtml(group.note)} · ${group.files.length} 个文件</span>
          </div>
          <div class="history-list artifact-group-files">
            ${group.files.slice(-6).reverse().map(renderAgentFileItem).join("")}
            ${group.files.length > 6 ? `<span class="history-item-meta artifact-more">仅显示最新 6 个，完整文件可通过项目目录查看。</span>` : ""}
          </div>
        </section>
      `;
    })
    .join("");
}

function renderAgentChapterSwitcher(files) {
  const chapters = Array.from(
    new Map(
      files
        .filter((file) => file.startsWith("chapters/") && /_final\.md$/.test(file))
        .map((file) => [extractAgentChapterNo(file), file])
        .filter(([chapterNo]) => chapterNo),
    ),
  )
    .map(([chapterNo, file]) => ({ chapterNo, file }))
    .sort((left, right) => left.chapterNo - right.chapterNo);
  if (!chapters.length) {
    agentChapterSwitcherInput.innerHTML = `<option value="">暂无可阅读 Agent 章节</option>`;
    agentChapterSwitcherInput.value = "";
    return;
  }
  const currentValue = agentChapterSwitcherInput.value || (agentChapterNoInput.value ? String(agentChapterNoInput.value) : "");
  agentChapterSwitcherInput.innerHTML = `<option value="">选择 Agent 章节快速切换</option>${chapters
    .map((chapter) => `<option value="${chapter.chapterNo}">第 ${escapeHtml(chapter.chapterNo)} 章 · ${escapeHtml(chapter.file)}</option>`)
    .join("")}`;
  agentChapterSwitcherInput.value = chapters.some((chapter) => String(chapter.chapterNo) === String(currentValue)) ? String(currentValue) : "";
}

function isAgentProjectDoc(file) {
  return ["idea.txt", "story_bible.md", "outline.md", "characters.md", "style_guide.md"].includes(file);
}

function renderAgentFileItem(file) {
  const isChapter = file.startsWith("chapters/") && file.endsWith(".md");
  const isReview = file.startsWith("review_logs/") && file.endsWith(".json");
  const isFinal = /_final\.md$/.test(file);
  const chapterNo = extractAgentChapterNo(file);
  const kind = describeAgentFile(file);
  const actionLabel = isChapter ? (isFinal ? "用作当前修订稿" : "用作修订基准") : isReview ? "用作审查参考" : "预览";
  return `
        <div class="knowledge-item">
          <span class="history-item-title">${escapeHtml(file)}</span>
          <span class="history-item-meta">${escapeHtml(kind)}</span>
          <div class="inline-actions">
            ${isFinal && chapterNo ? `<button type="button" class="ghost primary-action" data-agent-open-chapter="${chapterNo}">阅读第 ${chapterNo} 章</button>` : ""}
            <button type="button" class="ghost" data-agent-file-preview="${escapeHtml(file)}">预览</button>
            ${isChapter ? `<button type="button" class="ghost${isFinal ? " primary-action" : ""}" data-agent-base-file="${escapeHtml(file)}">${actionLabel}</button>` : ""}
            ${isReview ? `<button type="button" class="ghost" data-agent-review-file="${escapeHtml(file)}">${actionLabel}</button>` : ""}
          </div>
        </div>
      `;
}

function extractAgentChapterNo(file) {
  const match = String(file || "").match(/chapter_(\d{3})_/);
  return match ? Number(match[1]) : null;
}

function describeAgentFile(file) {
  if (file === "idea.txt") return "项目创意原文";
  if (file === "story_bible.md") return "故事圣经";
  if (file === "outline.md") return "章节/剧情总纲";
  if (file === "characters.md") return "人物设定";
  if (file === "style_guide.md") return "文风指南";
  if (/_draft\.md$/.test(file)) return "初稿版本";
  if (/_final\.md$/.test(file)) return "当前最终稿，通常优先作为修订基准";
  if (/_user_rev\d+\.md$/.test(file)) return "用户要求驱动的修订稿";
  if (/_rev\d+\.md$/.test(file)) return "审查驱动的自动修订稿";
  if (/review_\d+\.json$/.test(file)) return "审查记录，可作为修订参考";
  return "Agent 产物";
}

function formatReviewItems(items) {
  if (!Array.isArray(items) || !items.length) {
    return "无";
  }
  return items
    .map((item) => {
      if (typeof item === "string") return item;
      return [item.dimension || item.type, item.severity, item.problem || item.message].filter(Boolean).join(" / ");
    })
    .join("；");
}

function renderAgentReviews(reviews) {
  if (!reviews.length) {
    agentLatestReview.className = "history-empty";
    agentLatestReview.textContent = "生成或读取 Agent 章节后，这里显示最新审查结果。";
    agentReviewList.className = "history-empty";
    agentReviewList.textContent = "当前章节没有审查记录。";
    return;
  }

  const latest = reviews[reviews.length - 1];
  const latestReview = latest.content || {};
  const latestIssues = formatReviewItems(latestReview.issues);
  const latestFocus = formatReviewItems(latestReview.revision_focus);
  const latestSuggestions = formatReviewItems(latestReview.suggestions);
  const latestStatus = agentFinalStatus(Boolean(latestReview.pass));
  agentLatestReview.className = "review-card review-card-strong";
  agentLatestReview.innerHTML = `
    <span class="history-item-title">${escapeHtml(latest.file)} · 分数 ${escapeHtml(latestReview.score ?? "-")} · ${escapeHtml(latestStatus.label)}</span>
    <span class="history-item-meta">问题：${escapeHtml(latestIssues)}</span>
    <span class="history-item-meta">建议：${escapeHtml(latestSuggestions)}</span>
    <span class="history-item-meta">修订重点：${escapeHtml(latestFocus)}</span>
    <div class="inline-actions">
      <button type="button" class="ghost primary-action" data-agent-review-file="${escapeHtml(latest.file)}">使用这份审查</button>
    </div>
  `;

  agentReviewList.className = "history-list";
  const visibleReviews = reviews.slice(-5).reverse();
  agentReviewList.innerHTML = visibleReviews
    .map((entry) => {
      const review = entry.content || {};
      const issues = formatReviewItems(review.issues);
      const focus = formatReviewItems(review.revision_focus);
      const status = agentFinalStatus(Boolean(review.pass));
      return `
        <div class="review-card">
          <span class="history-item-title">${escapeHtml(entry.file)} · 分数 ${escapeHtml(review.score ?? "-")} · ${escapeHtml(status.label)}</span>
          <span class="history-item-meta">问题：${escapeHtml(issues)}</span>
          <span class="history-item-meta">修订重点：${escapeHtml(focus)}</span>
          <div class="inline-actions">
            <button type="button" class="ghost" data-agent-review-file="${escapeHtml(entry.file)}">使用这份审查</button>
          </div>
        </div>
      `;
    })
    .join("") + (reviews.length > visibleReviews.length ? `<span class="history-item-meta artifact-more">仅显示最新 ${visibleReviews.length} 条审查记录。</span>` : "");
}

function renderAgentRun(run) {
  const summary = run.summary || {};
  const status = agentRunStatusMeta(run);
  const statusText = status.label;
  const chapters = Array.isArray(run.chapters) ? run.chapters : [];
  const errors = Array.isArray(run.errors) ? run.errors : [];
  const chapterRows = chapters.length
    ? chapters
        .map((chapter) => {
          const label = {
            succeeded: "成功",
            skipped: "跳过",
            failed: "失败",
            running: "生成中",
          }[chapter.status] || chapter.status || "未知";
          const meta = chapter.status === "failed"
            ? chapter.error?.message || "生成失败"
            : chapter.status === "skipped"
              ? "已有最终稿，已跳过"
              : [chapter.final_file, chapter.final_ready === true ? "已过审" : chapter.review_pass === false || chapter.final_ready === false ? "候选稿，建议继续修订" : ""].filter(Boolean).join(" · ");
          const canOpen = (chapter.status === "succeeded" || chapter.status === "skipped") && chapter.chapter_no;
          return `
            <div class="knowledge-item">
              <span class="history-item-title">第 ${escapeHtml(chapter.chapter_no)} 章 · ${escapeHtml(label)}</span>
              <span class="history-item-meta">${escapeHtml(meta || "无详情")}</span>
              ${canOpen ? `<div class="inline-actions"><button type="button" class="ghost primary-action" data-agent-open-chapter="${escapeHtml(chapter.chapter_no)}">打开正文</button>${chapter.final_file ? `<button type="button" class="ghost" data-agent-file-preview="${escapeHtml(chapter.final_file)}">预览文件</button>` : ""}</div>` : ""}
            </div>
          `;
        })
        .join("")
    : `<div class="knowledge-item"><span class="history-item-meta">暂无章节结果。</span></div>`;
  const errorRows = errors.length
    ? errors.map((error) => `<div class="knowledge-item"><span class="history-item-meta">第 ${escapeHtml(error.chapter_no)} 章 · ${escapeHtml(error.type || "Error")} · ${escapeHtml(error.message || "")}</span></div>`).join("")
    : "";

  renderAgentPreview(
    `Agent 批量生产 · ${statusText}`,
    `Run ID: ${run.run_id}\n范围: ${run.start_chapter_no}-${run.end_chapter_no}\n成功: ${summary.succeeded || 0} · 跳过: ${summary.skipped || 0} · 失败: ${summary.failed || 0}\n\n${pretty(run)}`,
    "批量生产结果",
  );
  agentReviewList.className = "history-list";
  agentReviewList.innerHTML = `
    <div class="review-card review-card-strong">
      <span class="history-item-title">${escapeHtml(statusText)} · ${escapeHtml(run.run_id || "")}</span>
      <span class="history-item-meta">范围：第 ${escapeHtml(run.start_chapter_no)}-${escapeHtml(run.end_chapter_no)} 章 · 当前：${escapeHtml(run.current_chapter_no || "-")}</span>
      <span class="history-item-meta">成功 ${escapeHtml(summary.succeeded || 0)} · 跳过 ${escapeHtml(summary.skipped || 0)} · 失败 ${escapeHtml(summary.failed || 0)}</span>
      <span class="history-item-meta">${escapeHtml(status.detail)} · ${escapeHtml(agentRunHeartbeatText(run))}</span>
    </div>
    ${chapterRows}
    ${errorRows}
  `;
}

function resetModelProfileForm() {
  modelProfileIdInput.value = "";
  delete modelProfileIdInput.dataset.provider;
  delete modelProfileIdInput.dataset.baseUrl;
  delete modelProfileIdInput.dataset.modelName;
  modelProfileNameInput.value = "";
  modelProviderInput.value = "deepseek";
  modelApiKeyInput.value = "";
  renderModelOptions(true);
  modelBaseUrlInput.value = "https://api.deepseek.com";
  modelTemperatureInput.value = "0.7";
  modelMaxTokensInput.value = "3000";
  modelMockLlmInput.value = "false";
}

function renderModelOptions(force = false) {
  const defaults = PROVIDER_DEFAULTS[modelProviderInput.value];
  const previousValue = modelNameInput.value;
  modelNameOptions.innerHTML = "";
  (defaults?.models || []).forEach((model) => {
    const option = document.createElement("option");
    option.value = model;
    modelNameOptions.appendChild(option);
  });
  modelNameInput.value = force ? defaults?.modelName || "" : previousValue || defaults?.modelName || "";
}

function applyProviderDefaults(force = false) {
  const defaults = PROVIDER_DEFAULTS[modelProviderInput.value];
  if (!defaults) {
    return;
  }
  renderModelOptions(force);
  if (force || !modelBaseUrlInput.value.trim() || Object.values(PROVIDER_DEFAULTS).some((item) => item.baseUrl === modelBaseUrlInput.value.trim())) {
    modelBaseUrlInput.value = defaults.baseUrl;
  }
}

function fillModelProfileForm(profile) {
  modelProfileIdInput.value = profile.id;
  modelProfileIdInput.dataset.provider = profile.provider;
  modelProfileIdInput.dataset.baseUrl = profile.base_url;
  modelProfileIdInput.dataset.modelName = profile.model_name;
  modelProfileNameInput.value = profile.name;
  modelProviderInput.value = profile.provider;
  modelApiKeyInput.value = "";
  renderModelOptions(false);
  modelNameInput.value = profile.model_name;
  modelBaseUrlInput.value = profile.base_url;
  modelTemperatureInput.value = String(profile.temperature);
  modelMaxTokensInput.value = String(profile.max_tokens);
  modelMockLlmInput.value = String(profile.mock_llm);
}

function hasModelIdentityChanged() {
  if (!modelProfileIdInput.value) {
    return false;
  }
  return (
    cleanProvider(modelProviderInput.value) !== cleanProvider(modelProfileIdInput.dataset.provider || "") ||
    cleanModelText(modelBaseUrlInput.value) !== cleanModelText(modelProfileIdInput.dataset.baseUrl || "") ||
    cleanModelText(modelNameInput.value) !== cleanModelText(modelProfileIdInput.dataset.modelName || "")
  );
}

function modelProfileNameForCreate() {
  const name = cleanModelText(modelProfileNameInput.value);
  if (name && !modelProfilesCache.some((profile) => profile.name === name)) {
    return name;
  }
  const base = `${cleanProvider(modelProviderInput.value)}-${cleanModelText(modelNameInput.value)}`.replaceAll("/", "-");
  let candidate = base;
  let index = 2;
  while (modelProfilesCache.some((profile) => profile.name === candidate)) {
    candidate = `${base}-${index}`;
    index += 1;
  }
  return candidate;
}

function renderModelProfiles(profiles) {
  if (!profiles.length) {
    modelProfileList.className = "history-empty";
    modelProfileList.textContent = "暂无模型配置。";
    return;
  }
  modelProfileList.className = "history-list";
  modelProfileList.innerHTML = profiles
    .map(
      (profile) => `
        <div class="knowledge-item">
          <span class="history-item-title">${escapeHtml(profile.name)}${profile.is_active ? " · 当前激活" : ""}</span>
          <span class="history-item-meta">${escapeHtml(profile.provider)} · ${escapeHtml(profile.model_name)} · ${escapeHtml(profile.base_url)}</span>
          <span class="history-item-meta">Key: ${escapeHtml(profile.api_key_masked || "未设置")} · Temp ${escapeHtml(profile.temperature)} · Max ${profile.max_tokens}</span>
          <div class="action-row compact-actions">
            <button type="button" class="ghost action-half" data-profile-edit="${profile.id}">编辑</button>
            <button type="button" class="ghost action-half" data-profile-activate="${profile.id}" ${profile.is_active ? "disabled" : ""}>${profile.is_active ? "已激活" : "激活"}</button>
          </div>
          <div class="action-row compact-actions">
            <button type="button" class="ghost action-half" data-profile-delete="${profile.id}">删除</button>
            <span></span>
          </div>
        </div>
      `,
    )
    .join("");
}

async function request(path, options = {}) {
  const method = String(options.method || "GET").toUpperCase();
  let requestPath = path;
  const controller = new AbortController();
  const timeoutMs = options.timeoutMs ?? REQUEST_TIMEOUT_MS;
  const timeoutMessage = options.timeoutMessage || null;
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);
  const { timeoutMs: _timeoutMs, timeoutMessage: _timeoutMessage, headers, ...fetchOptions } = options;
  if (method === "GET") {
    const separator = path.includes("?") ? "&" : "?";
    requestPath = `${path}${separator}_=${Date.now()}`;
  }
  try {
    const response = await fetch(requestPath, {
      ...fetchOptions,
      headers: { "Content-Type": "application/json", ...(headers || {}) },
      cache: "no-store",
      signal: controller.signal,
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(formatApiError(data, `请求失败: ${response.status}`));
    }
    return data;
  } catch (error) {
    if (error instanceof Error && error.name !== "AbortError" && !(error instanceof TypeError)) {
      throw error;
    }
    if (error?.name === "AbortError" && timeoutMessage) {
      throw new Error(timeoutMessage);
    }
    throw new Error(formatNetworkError(error));
  } finally {
    window.clearTimeout(timeoutId);
  }
}

async function uploadRequest(path, files) {
  const formData = new FormData();
  Array.from(files).forEach((file) => formData.append("files", file, file.webkitRelativePath || file.name));
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  try {
    const response = await fetch(path, { method: "POST", body: formData, signal: controller.signal });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(formatApiError(data, `上传失败: ${response.status}`));
    }
    return data;
  } catch (error) {
    if (error instanceof Error && error.name !== "AbortError" && !(error instanceof TypeError)) {
      throw error;
    }
    throw new Error(formatNetworkError(error));
  } finally {
    window.clearTimeout(timeoutId);
  }
}

async function fetchChapterHistory(projectId, silent = false) {
  if (!projectId) {
    renderHistory([]);
    return;
  }
  try {
    const chapters = await request(`/api/v1/chapters?project_id=${projectId}&limit=12`);
    renderHistory(chapters);
    saveState();
  } catch (error) {
    if (!silent) setMessage(error.message, "error");
  }
}

async function fetchKnowledgeList(silent = false) {
  try {
    const params = new URLSearchParams({ limit: "20" });
    if (knowledgeQueryInput.value.trim()) {
      params.set("query", knowledgeQueryInput.value.trim());
    }
    if (knowledgeFileTypeInput.value) {
      params.set("file_type", knowledgeFileTypeInput.value);
    }
    const records = await request(`/api/v1/knowledge/novels?${params.toString()}`);
    renderKnowledgeList(records);
    saveState();
  } catch (error) {
    if (!silent) setMessage(error.message, "error");
  }
}

async function fetchModelProfiles(activeOnly = false) {
  try {
    const profiles = await request("/api/v1/settings/llm-profiles");
    renderModelProfiles(profiles);
    renderModelOptions();
    if (profiles.length && !modelProfileIdInput.value) {
      fillModelProfileForm(profiles[0]);
    }
  } catch (error) {
    console.error("fetchModelProfiles error:", error);
  }
}

async function fetchModelStatus(silent = true) {
  try {
    const data = await request("/api/v1/settings/llm-status");
    updateModelStatusCard(data);
    setWorkflowState({ modelReady: data.ready });
    updateGenerateGuards();
  } catch (error) {
    if (!silent) setMessage(error.message, "error");
  }
}

async function fetchRoleBindings(silent = true) {
  try {
    const data = await request("/api/v1/settings/llm-role-bindings");
    renderRoleStatuses(data.bindings || []);
    if (data.bindings) {
      data.bindings.forEach((b) => {
        if (b.role === "outline" && outlineRoleProfileInput) outlineRoleProfileInput.value = b.profile_id || "";
        if (b.role === "writer" && writerRoleProfileInput) writerRoleProfileInput.value = b.profile_id || "";
        if (b.role === "reviewer" && reviewerRoleProfileInput) reviewerRoleProfileInput.value = b.profile_id || "";
      });
    }
  } catch (error) {
    if (!silent) setMessage(error.message, "error");
  }
}

async function fetchOutlineRun(projectTitle, runId) {
  const encoded = encodeURIComponent(projectTitle);
  return request(`/api/v1/outlines/runs/${encoded}/${runId}`);
}

async function waitForOutlineRun(pending) {
  const projectTitle = pending.projectTitle;
  const runId = pending.runId;
  const encoded = encodeURIComponent(projectTitle);
  const startTime = Date.now();
  const maxWait = 600000;
  while (true) {
    const run = await request(`/api/v1/outlines/runs/${encoded}/${runId}`);
    if (run.status === "completed") {
      return run.result?.outline;
    }
    if (run.status === "failed") {
      throw new Error(run.error?.message || "总纲任务失败");
    }
    if (Date.now() - startTime > maxWait) {
      throw new Error("总纲任务等待超时，请稍后查看结果。");
    }
    renderOutlineRunSummary(run);
    await new Promise((resolve) => setTimeout(resolve, 3000));
  }
}

function renderOutlineRunSummary(run) {
  const el = document.querySelector("#outline-change-summary");
  if (!el) return;
  el.className = "";
  if (run.status === "completed") {
    el.textContent = `总纲任务已完成。`;
  } else if (run.status === "failed") {
    el.textContent = `总纲任务失败：${run.error?.message || "未知错误"}`;
  } else {
    const elapsed = run.elapsed_seconds ? Math.round(run.elapsed_seconds) : 0;
    el.textContent = `总纲任务进行中... 已等待 ${elapsed}秒`;
  }
}

async function fetchAgentFiles(projectName, silent = false) {
  if (!projectName?.trim()) return;
  try {
    const data = await request(`/api/v1/agent/projects/${encodeURIComponent(projectName)}/files`);
    renderAgentFiles(data.files || []);
    renderAgentChapterSwitcher(data.files || []);
    if (!silent) saveState();
  } catch (error) {
    if (!silent) setMessage(error.message, "error");
  }
}

async function fetchAgentRuns(projectName) {
  return request(`/api/v1/agent/projects/${encodeURIComponent(projectName)}/runs`);
}

async function fetchAgentRun(projectName, runId) {
  return request(`/api/v1/agent/projects/${encodeURIComponent(projectName)}/runs/${runId}`);
}

async function fetchAgentChapterDetails(projectName, chapterNo, silent = false) {
  if (!projectName?.trim()) return;
  try {
    const data = await request(`/api/v1/agent/projects/${encodeURIComponent(projectName)}/chapters/${chapterNo}`);
    if (data.content) {
      renderAgentReaderWithStatus(data.content, chapterNo, data.final_ready);
      setReadableDocument({ title: `Agent 第 ${chapterNo} 章`, content: data.content, kind: "Agent 章节" });
    }
    if (data.reviews?.length) {
      renderAgentReviews(data.reviews);
    }
    if (data.latest_review) {
      renderAgentOperationSummary(`第 ${chapterNo} 章审查`, data.latest_review.items || []);
    }
    updateSidebarAgentInfo({ project_name: projectName, phase: `第 ${chapterNo} 章` });
    if (!silent) saveState();
  } catch (error) {
    if (!silent) setMessage(error.message, "error");
  }
}

let agentRunsAutoRefreshTimer = null;

function refreshAgentRunsIfNeeded(silent = true) {
  const projectName = agentProjectNameInput?.value?.trim();
  if (!projectName) return;
  fetchAgentRuns(projectName).then((data) => {
    renderAgentRunList(data.runs || []);
  }).catch((err) => {
    if (!silent) console.error("refreshAgentRuns error:", err);
  });
}

function startAgentRunsAutoRefresh() {
  stopAgentRunsAutoRefresh();
  agentRunsAutoRefreshTimer = setInterval(() => refreshAgentRunsIfNeeded(true), 10000);
}

function stopAgentRunsAutoRefresh() {
  if (agentRunsAutoRefreshTimer) {
    clearInterval(agentRunsAutoRefreshTimer);
    agentRunsAutoRefreshTimer = null;
  }
}

function renderAgentRunList(runs) {
  if (!agentReviewList) return;
  if (!runs.length) {
    agentReviewList.className = "history-empty";
    agentReviewList.textContent = "暂无 Agent 任务记录。";
    return;
  }
  agentReviewList.className = "history-list";
  agentReviewList.innerHTML = runs.map((run) => {
    const meta = agentRunStatusMeta(run);
    return `<div class="history-item" data-agent-open-run="${escapeHtml(run.run_id)}">
      <span class="history-dot" style="background:${meta.color}"></span>
      <span class="history-title">${escapeHtml(run.run_id || "?")}</span>
      <span class="history-meta">${escapeHtml(meta.label)}</span>
    </div>`;
  }).join("");
}

async function openAgentChapter(projectName, chapterNo) {
  const data = await request(`/api/v1/agent/projects/${encodeURIComponent(projectName)}/chapters/${chapterNo}`);
  if (data.content) {
    renderAgentReaderWithStatus(data.content, chapterNo, data.final_ready);
    setReadableDocument({ title: `Agent 第 ${chapterNo} 章`, content: data.content, kind: "Agent 章节" });
    agentChapterNoInput.value = chapterNo;
  }
  if (data.reviews?.length) {
    renderAgentReviews(data.reviews);
  }
  if (data.latest_review) {
    renderAgentOperationSummary(`第 ${chapterNo} 章审查`, data.latest_review.items || []);
  }
  updateSidebarAgentInfo({ project_name: projectName, phase: `第 ${chapterNo} 章` });
  saveState();
}

async function previewAgentFile(projectName, filename) {
  const data = await request(`/api/v1/agent/projects/${encodeURIComponent(projectName)}/file?filename=${encodeURIComponent(filename)}`);
  if (data.content) {
    renderAgentPreview(data.filename || filename, data.content, data.kind || "Agent 文件");
    setReadableDocument({ title: data.filename || filename, content: data.content, kind: data.kind || "Agent 文件", filename: data.filename || filename });
  }
  saveState();
}

async function waitForAgentRun(projectName, runId) {
  const startTime = Date.now();
  const maxWait = 600000;
  while (true) {
    const run = await request(`/api/v1/agent/projects/${encodeURIComponent(projectName)}/runs/${runId}`);
    if (run.status === "completed" || run.status === "failed") {
      return run;
    }
    if (Date.now() - startTime > maxWait) {
      throw new Error("Agent 任务等待超时，请稍后查看结果。");
    }
    renderAgentOptimizationRun(run);
    await new Promise((resolve) => setTimeout(resolve, 5000));
  }
}

async function waitForAgentOperationRun(projectName, runId) {
  return waitForAgentRun(projectName, runId);
}

function isAgentOptimizationRun(run) {
  return run.command?.includes("optimize") || run.run_id?.includes("optimize");
}

function renderAgentOptimizationRun(run) {
  const el = agentLatestReview;
  if (!el) return;
  el.className = "";
  const meta = agentRunStatusMeta(run);
  el.innerHTML = `<div><strong>${escapeHtml(run.run_id || "?")}</strong> · <span style="color:${meta.color}">${escapeHtml(meta.label)}</span></div>
    <div>${escapeHtml(run.current_step || run.message || "进行中...")}</div>
    ${run.elapsed_seconds ? `<div>已等待 ${Math.round(run.elapsed_seconds)}秒</div>` : ""}`;
}

async function openOptimizedChapterIfReady(projectName, run) {
  if (run.status !== "completed") return;
  const result = run.result || {};
  const chapterNo = result.chapter_no || result.last_chapter_no;
  if (chapterNo) {
    await openAgentChapter(projectName, chapterNo);
  }
  await fetchAgentFiles(projectName, true);
}

function updateAgentGeneratedEntrySummary(chapters, status) {
  if (!chapters?.length) return;
  const latest = chapters[chapters.length - 1];
  agentSummary.textContent = `${chapters.length} 章 · ${status || "完成"}`;
  return latest;
}

async function refreshQueuedAgentOptimization(projectName, queuedRun, message) {
  setMessage(message);
  renderAgentOptimizationRun(queuedRun);
  const run = await waitForAgentOperationRun(projectName, queuedRun.run_id);
  await openOptimizedChapterIfReady(projectName, run);
  await fetchAgentFiles(projectName, true);
  if (run.status === "completed") {
    setMessage("Agent 优化任务已完成。", "success");
  } else {
    setMessage(`Agent 任务状态：${run.status}`, "error");
  }
}

async function reviseOutline(projectId, feedback) {
  if (!projectId) {
    setMessage("请先创建或填写项目 ID。", "error");
    return;
  }
  if (!feedback.trim()) {
    setMessage("请先填写总纲修改要求。", "error");
    return;
  }
  const run = await request("/api/v1/outlines/revise-run", {
    method: "POST",
    body: JSON.stringify({ project_id: projectId, outline_id: currentOutline?.id || null, feedback, preserve_existing_chapters: true }),
    timeoutMs: LONG_GENERATION_TIMEOUT_MS,
    timeoutMessage: "总纲修改任务提交超时。请稍后重试，或检查网络连接。",
  });
  const projectTitle = run.project_title || projectForm.elements.namedItem("title")?.value?.trim() || "untitled-project";
  setPendingOutlineRun({ projectId, projectTitle, runId: run.run_id, command: run.command });
  const data = await waitForOutlineRun(getPendingOutlineRun());
  currentOutline = data;
  outlineSummary.textContent = `v${data.version} · 已调整`;
  setWorkflowState({ outlineReady: true });
  outlineOutput.textContent = pretty(data);
  updateSidebarOutlineInfo(data);
  renderOutlineChangeSummary(data);
  saveState();
  setMessage("总纲已调整完成。", "success");
}

function showFormalReviseSection() {
  if (formalReviseSection) formalReviseSection.style.display = "";
}

function hideFormalReviseSection() {
  if (formalReviseSection) formalReviseSection.style.display = "none";
}

async function loadChapterById(chapterId, silent = false) {
  if (!chapterId) {
    if (!silent) setMessage("请先填写要读取的章节 ID。", "error");
    return;
  }
  try {
    const data = await request(`/api/v1/chapters/${chapterId}`);
    chapterSummary.textContent = `第 ${data.chapter_no} 章 · ${data.title}`;
    setWorkflowState({ formalReady: true });
    chapterIdInput.value = data.id;
    if (chapterSwitcherInput) chapterSwitcherInput.value = String(data.id);
    hideDraftReviewPanel();
    showFormalReviseSection();
    renderReader(data);
    renderChapterReview(data);
    updateSidebarChapterInfo(data);
    saveState();
    if (!silent) setMessage("章节读取完成。", "success");
  } catch (error) {
    if (!silent) setMessage(error.message, "error");
  }
}

const generateOutlineFromProjectButton = document.querySelector("#generate-outline-from-project");

projectForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(projectForm).entries());
  setMessage("正在创建项目...");
  setBusy(true);
  try {
    const data = await request("/api/v1/projects", { method: "POST", body: JSON.stringify(payload) });
    syncOutlineProjectContext(data);
    projectIdInput.value = data.id;
    projectSummary.textContent = `${data.id} · ${data.title}`;
    projectOutput.textContent = pretty(data);
    updateSidebarProjectInfo(data);
    setWorkflowState({ projectReady: true });
    await fetchChapterHistory(data.id, true);
    saveState();
    setMessage("项目已创建，可继续生成总纲。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

loadProjectButton.addEventListener("click", async () => {
  const projectId = Number(projectIdInput.value);
  if (!projectId) {
    setMessage("请先填写项目 ID。", "error");
    return;
  }
  setMessage("正在读取项目...");
  setBusy(true);
  try {
    const data = await request(`/api/v1/projects/${projectId}`);
    syncOutlineProjectContext(data);
    projectSummary.textContent = `${data.id} · ${data.title}`;
    projectOutput.textContent = pretty(data);
    updateSidebarProjectInfo(data);
    setWorkflowState({ projectReady: true });
    await fetchChapterHistory(data.id, true);
    saveState();
    setMessage("项目读取完成。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

generateOutlineFromProjectButton?.addEventListener("click", async () => {
  if (!(await guardGeneration())) return;
  const payload = Object.fromEntries(new FormData(projectForm).entries());
  setMessage("正在创建项目并生成总纲...");
  setBusy(true);
  try {
    const projectData = await request("/api/v1/projects", { method: "POST", body: JSON.stringify(payload) });
    syncOutlineProjectContext(projectData);
    projectIdInput.value = projectData.id;
    projectSummary.textContent = `${projectData.id} · ${projectData.title}`;
    projectOutput.textContent = pretty(projectData);
    updateSidebarProjectInfo(projectData);
    setWorkflowState({ projectReady: true });
    const run = await request("/api/v1/outlines/generate-run", {
      method: "POST",
      body: JSON.stringify({ project_id: projectData.id }),
      timeoutMs: LONG_GENERATION_TIMEOUT_MS,
      timeoutMessage: "总纲生成任务提交超时。请稍后重试。",
    });
    const projectTitle = projectData.title || "untitled-project";
    setPendingOutlineRun({ projectId: projectData.id, projectTitle, runId: run.run_id, command: run.command });
    renderOutlineRunSummary(run);
    const data = await waitForOutlineRun(getPendingOutlineRun());
    currentOutline = data;
    outlineSummary.textContent = `v${data.version} · 已生成`;
    setWorkflowState({ outlineReady: true });
    outlineOutput.textContent = pretty(data);
    updateSidebarOutlineInfo(data);
    renderOutlineChangeSummary(data);
    await fetchChapterHistory(projectData.id, true);
    saveState();
    setMessage("项目和总纲已生成完成。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

outlineGenerateTabButton?.addEventListener("click", async () => {
  if (!(await guardGeneration())) return;
  const projectId = resolveProjectId();
  if (!projectId) {
    setMessage("请先创建项目，或手动填写项目 ID。", "error");
    return;
  }
  setMessage("正在生成总纲...");
  setBusy(true);
  try {
    const run = await request("/api/v1/outlines/generate-run", {
      method: "POST",
      body: JSON.stringify({ project_id: projectId }),
      timeoutMs: LONG_GENERATION_TIMEOUT_MS,
      timeoutMessage: "总纲生成任务提交超时。请稍后重试，或检查网络连接。",
    });
    const projectTitle = run.project_title || projectForm.elements.namedItem("title")?.value?.trim() || "untitled-project";
    setPendingOutlineRun({ projectId, projectTitle, runId: run.run_id, command: run.command });
    renderOutlineRunSummary(run);
    const data = await waitForOutlineRun(getPendingOutlineRun());
    currentOutline = data;
    outlineSummary.textContent = `v${data.version} · 已生成`;
    setWorkflowState({ outlineReady: true });
    outlineOutput.textContent = pretty(data);
    updateSidebarOutlineInfo(data);
    renderOutlineChangeSummary(data);
    saveState();
    setMessage("总纲生成完成。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

outlineLoadTabButton?.addEventListener("click", async () => {
  const projectId = resolveProjectId();
  if (!projectId) {
    setMessage("请先创建或填写项目 ID。", "error");
    return;
  }
  setMessage("正在读取最新总纲...");
  setBusy(true);
  try {
    const data = await request(`/api/v1/outlines/latest/${projectId}`);
    currentOutline = data;
    outlineSummary.textContent = `v${data.version} · 已加载`;
    setWorkflowState({ outlineReady: true });
    outlineOutput.textContent = pretty(data);
    updateSidebarOutlineInfo(data);
    if (data.outline_json?.project_snapshot) {
      syncOutlineProjectContext(data.outline_json.project_snapshot);
    }
    renderOutlineChangeSummary(data);
    saveState();
    setMessage("已读取最新总纲。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

outlineReviewButton?.addEventListener("click", async () => {
  if (!currentOutline?.id) {
    setMessage("请先生成或读取总纲。", "error");
    return;
  }
  setMessage("正在 AI 审查总纲...");
  setBusy(true);
  try {
    const data = await request(`/api/v1/outlines/review/${currentOutline.id}`, {
      method: "POST",
      timeoutMs: LONG_GENERATION_TIMEOUT_MS,
      timeoutMessage: "总纲审查超时。请稍后重试。",
    });
    currentOutline = data;
    outlineOutput.textContent = pretty(data);
    renderOutlineChangeSummary(data);
    saveState();
    setMessage("总纲 AI 审查完成。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

outlineReviseButton.addEventListener("click", async () => {
  const feedback = outlineReviseFeedbackInput.value.trim();
  if (!feedback) {
    setMessage("请先填写总纲修改要求。", "error");
    return;
  }
  if (!resolveProjectId()) {
    setMessage("请先创建或填写项目 ID。", "error");
    return;
  }
  if (!(await guardGeneration())) return;
  setMessage("正在根据要求调整总纲...");
  setBusy(true);
  try {
    await reviseOutline(resolveProjectId(), feedback);
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

generateOutlineButton?.addEventListener("click", async () => {
  if (!(await guardGeneration())) return;
  const projectId = Number(projectIdInput.value);
  if (!projectId) {
    setMessage("请先创建项目，或手动填写项目 ID。", "error");
    return;
  }
  setMessage("正在生成总纲...");
  setBusy(true);
  try {
    const run = await request("/api/v1/outlines/generate-run", {
      method: "POST",
      body: JSON.stringify({ project_id: projectId }),
      timeoutMs: LONG_GENERATION_TIMEOUT_MS,
      timeoutMessage: "总纲生成任务提交超时。请稍后重试，或检查网络连接。",
    });
    const projectTitle = run.project_title || projectForm.elements.namedItem("title")?.value?.trim() || "untitled-project";
    setPendingOutlineRun({ projectId, projectTitle, runId: run.run_id, command: run.command });
    renderOutlineRunSummary(run);
    const data = await waitForOutlineRun(getPendingOutlineRun());
    currentOutline = data;
    outlineSummary.textContent = `v${data.version} · 已生成`;
    setWorkflowState({ outlineReady: true });
    outlineOutput.textContent = pretty(data);
    updateSidebarOutlineInfo(data);
    renderOutlineChangeSummary(data);
    saveState();
    setMessage("总纲生成完成。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

loadChapterButton.addEventListener("click", async () => {
  setMessage("正在读取章节...");
  setBusy(true);
  try {
    await loadChapterById(Number(chapterIdInput.value));
  } finally {
    setBusy(false);
  }
});

generateChapterButton.addEventListener("click", async () => {
  if (!(await guardGeneration())) return;
  const projectId = Number(projectIdInput.value);
  const chapterNo = Number(chapterNoInput.value || 1);
  if (!projectId) {
    setMessage("请先提供项目 ID。", "error");
    return;
  }
  setMessage(`正在生成第 ${chapterNo} 章...`);
  setBusy(true);
  try {
    const data = await request("/api/v1/chapters/generate", {
      method: "POST",
      body: JSON.stringify({ project_id: projectId, chapter_no: chapterNo }),
      timeoutMs: FORMAL_CHAPTER_TIMEOUT_MS,
      timeoutMessage: `正式章节生成超时。第 ${chapterNo} 章需要等待模型完整返回正文与校验结果，请稍后重试，或检查模型响应速度与网络连接。`,
    });
    chapterSummary.textContent = `第 ${data.chapter_no} 章 · ${data.title}`;
    setWorkflowState({ formalReady: true });
    chapterIdInput.value = data.id;
    hideDraftReviewPanel();
    renderReader(data);
    renderChapterReview(data);
    updateSidebarChapterInfo(data);
    await fetchChapterHistory(projectId, true);
    await refreshDeliveryStatus(true);
    saveState();
    setMessage("章节已直接入库。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

function showDraftReviewPanel(chapterId) {
  draftReviewPanel.dataset.state = "active";
  draftReviewPanel.dataset.chapterId = chapterId;
  if (draftReviewStatus) draftReviewStatus.textContent = `草稿已生成，等待确认 · 章节 ID ${chapterId}`;
  if (draftReviewHint) draftReviewHint.textContent = "请先阅读正文和 AI 审查建议。确认满意后点击「确认入库」；如需修改，填写修订要求后点击「修订草稿」。";
  if (chapterReviseFeedbackInput) chapterReviseFeedbackInput.disabled = false;
  if (draftApproveButton) draftApproveButton.disabled = false;
  if (draftReviseButton) draftReviseButton.disabled = false;
}

function hideDraftReviewPanel() {
  draftReviewPanel.dataset.state = "idle";
  delete draftReviewPanel.dataset.chapterId;
  if (draftReviewStatus) draftReviewStatus.textContent = "人工审查 / 修订";
  if (draftReviewHint) draftReviewHint.textContent = "先点击上方「生成草稿（人工审查后再入库）」。生成后，这里会进入可确认、可修订的草稿审查状态。";
  if (chapterReviseFeedbackInput) chapterReviseFeedbackInput.disabled = true;
  if (draftApproveButton) draftApproveButton.disabled = true;
  if (draftReviseButton) draftReviseButton.disabled = true;
}

hideDraftReviewPanel();

generateDraftButton.addEventListener("click", async () => {
  if (!(await guardGeneration())) return;
  const projectId = Number(projectIdInput.value);
  const chapterNo = Number(chapterNoInput.value || 1);
  if (!projectId) {
    setMessage("请先提供项目 ID。", "error");
    return;
  }
  setMessage(`正在生成第 ${chapterNo} 章草稿（含 AI 审查）...`);
  setBusy(true);
  try {
    const data = await request("/api/v1/chapters/generate-draft", {
      method: "POST",
      body: JSON.stringify({ project_id: projectId, chapter_no: chapterNo }),
      timeoutMs: FORMAL_CHAPTER_TIMEOUT_MS,
      timeoutMessage: `草稿生成超时。第 ${chapterNo} 章需要等待模型完整返回正文与校验结果，请稍后重试。`,
    });
    chapterSummary.textContent = `第 ${data.chapter_no} 章 · ${data.title}（草稿）`;
    chapterIdInput.value = data.id;
    renderReader(data);
    renderChapterReview(data);
    updateSidebarChapterInfo(data);
    hideFormalReviseSection();
    showDraftReviewPanel(data.id);
    saveState();
    setMessage("草稿已生成，请审查正文和 AI 审查建议后决定「确认入库」或「修订草稿」。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

draftApproveButton.addEventListener("click", async () => {
  const chapterId = Number(draftReviewPanel.dataset.chapterId || chapterIdInput.value);
  if (!chapterId) {
    setMessage("没有待确认的草稿。", "error");
    return;
  }
  setMessage("正在将草稿确认入库...");
  setBusy(true);
  try {
    const data = await request("/api/v1/chapters/approve", {
      method: "POST",
      body: JSON.stringify({ chapter_id: chapterId }),
    });
    chapterSummary.textContent = `第 ${data.chapter_no} 章 · ${data.title}`;
    setWorkflowState({ formalReady: true });
    chapterIdInput.value = data.id;
    hideDraftReviewPanel();
    renderReader(data);
    renderChapterReview(data);
    await fetchChapterHistory(data.project_id, true);
    await refreshDeliveryStatus(true);
    saveState();
    setMessage("草稿已确认入库，正式章节已落库。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

draftReviseButton.addEventListener("click", async () => {
  const chapterId = Number(draftReviewPanel.dataset.chapterId || chapterIdInput.value);
  if (!chapterId) {
    setMessage("没有待修订的草稿。", "error");
    return;
  }
  const feedback = chapterReviseFeedbackInput.value.trim();
  if (!feedback) {
    setMessage("请先填写草稿修订要求。", "error");
    return;
  }
  if (!(await guardGeneration())) return;
  setMessage("正在按要求修订草稿...");
  setBusy(true);
  try {
    const data = await request("/api/v1/chapters/revise-draft", {
      method: "POST",
      body: JSON.stringify({ chapter_id: chapterId, feedback }),
      timeoutMs: FORMAL_CHAPTER_TIMEOUT_MS,
      timeoutMessage: "草稿修订超时，请稍后重试。",
    });
    chapterSummary.textContent = `第 ${data.chapter_no} 章 · ${data.title}（已修订）`;
    chapterIdInput.value = data.id;
    draftReviewPanel.dataset.chapterId = data.id;
    renderReader(data);
    renderChapterReview(data);
    updateSidebarChapterInfo(data);
    saveState();
    setMessage("草稿已修订，请再次审查后确认入库。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

reviseChapterButton.addEventListener("click", async () => {
  if (!(await guardGeneration())) return;
  const chapterId = Number(chapterIdInput.value);
  const feedback = chapterReviseFeedbackInput.value.trim();
  if (!chapterId) {
    setMessage("请先读取或生成一个正式章节。", "error");
    return;
  }
  if (!feedback) {
    setMessage("请先填写正式章节修订要求。", "error");
    return;
  }
  if (!window.confirm("确认修订当前正式章节？系统会创建同章节号的新正式版本。")) {
    return;
  }
  setMessage("正在修订正式章节并重新校验...");
  setBusy(true);
  try {
    const data = await request("/api/v1/chapters/revise", {
      method: "POST",
      body: JSON.stringify({ chapter_id: chapterId, feedback }),
      timeoutMs: FORMAL_CHAPTER_TIMEOUT_MS,
      timeoutMessage: "正式章节修订超时。当前操作需要等待模型完整返回修订正文与校验结果，请稍后重试，或检查模型响应速度与网络连接。",
    });
    chapterIdInput.value = data.id;
    chapterNoInput.value = data.chapter_no;
    chapterSummary.textContent = `第 ${data.chapter_no} 章 · 已修订`;
    setWorkflowState({ formalReady: true });
    renderReader(data);
    renderChapterReview(data);
    updateSidebarChapterInfo(data);
    await fetchChapterHistory(data.project_id, true);
    await refreshDeliveryStatus(true);
    showTab("chapter");
    saveState();
    setMessage("正式章节修订完成，并已重新进入校验链路。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

generateChapterRangeButton.addEventListener("click", async () => {
  if (!(await guardGeneration())) return;
  const projectId = Number(projectIdInput.value);
  const startChapterNo = Number(chapterRangeStartInput.value || 1);
  const endChapterNo = Number(chapterRangeEndInput.value || startChapterNo);
  if (!projectId) {
    setMessage("请先提供项目 ID。", "error");
    return;
  }
  if (startChapterNo < 1 || endChapterNo < startChapterNo) {
    setMessage("章节范围不合法。", "error");
    return;
  }
  setMessage(`正在批量生成第 ${startChapterNo}-${endChapterNo} 章...`);
  setBusy(true);
  try {
    const chapters = await request("/api/v1/chapters/generate-range", {
      method: "POST",
      body: JSON.stringify({ project_id: projectId, start_chapter_no: startChapterNo, end_chapter_no: endChapterNo }),
      timeoutMs: FORMAL_CHAPTER_TIMEOUT_MS,
      timeoutMessage: `正式章节批量生成超时。第 ${startChapterNo}-${endChapterNo} 章需要等待模型完整返回全部章节与校验结果，请稍后重试，或缩小批量范围后重试。`,
    });
    const latest = chapters[chapters.length - 1];
    if (latest) {
      chapterSummary.textContent = `已批量生成 ${chapters.length} 章 · 最新第 ${latest.chapter_no} 章`;
      setWorkflowState({ formalReady: true });
      chapterIdInput.value = latest.id;
      hideDraftReviewPanel();
      showFormalReviseSection();
      renderReader(latest);
      renderChapterReview(latest);
      updateSidebarChapterInfo(latest);
    }
    await fetchChapterHistory(projectId, true);
    await refreshDeliveryStatus(true);
    saveState();
    setMessage(`批量章节生成完成，共 ${chapters.length} 章。`, "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

function exportFormalChapters() {
  const projectId = Number(projectIdInput.value || outlineProjectIdInput.value);
  if (!projectId) {
    setMessage("请先创建或填写正式项目 ID。", "error");
    return;
  }
  downloadUrl(`/api/v1/chapters/export?project_id=${encodeURIComponent(projectId)}&limit=500`);
  setMessage("已开始批量导出正式章节 ZIP。", "success");
}

exportFormalChaptersButton.addEventListener("click", exportFormalChapters);
exportFormalChaptersInlineButtons.forEach((button) => button.addEventListener("click", exportFormalChapters));

agentInitProjectButton.addEventListener("click", async () => {
  if (!(await guardAgentGeneration(["outline"]))) return;
  setMessage("正在初始化 Agent 项目...");
  setBusy(true);
  try {
    const data = await request("/api/v1/agent/projects/init", {
      method: "POST",
      body: JSON.stringify({
        project_name: agentProjectNameInput.value,
        idea: agentIdeaInput.value,
      }),
      timeoutMs: AGENT_SYNC_TIMEOUT_MS,
      timeoutMessage: "Agent 项目初始化超时。当前操作需要等待模型完整返回项目设定文件，请稍后重试，或检查模型响应速度与网络连接。",
    });
    renderAgentFiles(data.files || []);
    renderAgentReviews([]);
    renderAgentPreview("Agent 项目已初始化", pretty(data), "初始化结果");
    agentSummary.textContent = "项目已初始化";
    saveState();
    setMessage("Agent 项目初始化完成。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

agentGenerateChapterButton.addEventListener("click", async () => {
  if (!(await guardAgentGeneration(["writer", "reviewer"]))) return;
  setMessage("正在通过 Agent 生成章节...");
  setBusy(true);
  try {
    const data = await request("/api/v1/agent/chapters/generate", {
      method: "POST",
      body: JSON.stringify({
        project_name: agentProjectNameInput.value,
        chapter_no: Number(agentChapterNoInput.value || 1),
      }),
      timeoutMs: AGENT_SYNC_TIMEOUT_MS,
      timeoutMessage: "Agent 单章生成超时。当前操作需要等待模型完整返回章节与审查结果，请稍后重试，或检查模型响应速度与网络连接。",
    });
    agentSummary.textContent = `Agent 第 ${data.chapter_no} 章 · 读取正文中`;
    await fetchAgentFiles(agentProjectNameInput.value, true);
    await fetchAgentChapterDetails(agentProjectNameInput.value, Number(agentChapterNoInput.value || 1), true);
    saveState();
    setMessage("Agent 章节生成完成。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

agentGenerateRangeButton.addEventListener("click", async () => {
  if (!(await guardAgentGeneration(["writer", "reviewer", "outline"]))) return;
  const startChapterNo = Number(agentRangeStartInput.value || 1);
  const endChapterNo = Number(agentRangeEndInput.value || startChapterNo);
  const projectName = agentProjectNameInput.value.trim();
  const idea = agentIdeaInput.value.trim();
  if (!projectName) {
    setMessage("请先填写 Agent 项目名称。", "error");
    return;
  }
  if (!idea) {
    setMessage("请先填写一句话创意，批量生成会自动初始化缺失的 Agent 项目文件。", "error");
    return;
  }
  if (startChapterNo < 1 || endChapterNo < startChapterNo) {
    setMessage("Agent 章节范围不合法。", "error");
    return;
  }
  setMessage(`正在批量生成 Agent 第 ${startChapterNo}-${endChapterNo} 章...`);
  setBusy(true);
  try {
    const queuedRun = await request("/api/v1/agent/chapters/generate-range", {
      method: "POST",
      body: JSON.stringify({
        project_name: projectName,
        start_chapter_no: startChapterNo,
        end_chapter_no: endChapterNo,
        skip_existing: true,
        continue_on_error: false,
        auto_init: true,
        idea,
      }),
    });
    renderAgentRun(queuedRun);
    setMessage(`Agent 批量任务已提交，正在生成第 ${startChapterNo}-${endChapterNo} 章...`);
    const data = await waitForAgentRun(projectName, queuedRun.run_id);
    const chapters = data.chapters || [];
    renderAgentRun(data);
    const latest = updateAgentGeneratedEntrySummary(chapters, data.status);
    await fetchAgentFiles(agentProjectNameInput.value, true);
    saveState();
    if (data.status === "failed") {
      setMessage(`Agent 批量生产在第 ${data.current_chapter_no || "?"} 章失败，已停止。${latest ? "可在结果列表打开已生成章节。" : ""}`, "error");
    } else {
      setMessage(`Agent 批量章节生成完成，共 ${chapters.length} 章。可在结果列表打开正文。`, "success");
    }
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

agentRunPipelineButton.addEventListener("click", async () => {
  if (!(await guardAgentGeneration(["outline", "writer", "reviewer"]))) return;
  const startChapterNo = Number(agentRangeStartInput.value || 1);
  const endChapterNo = Number(agentRangeEndInput.value || startChapterNo);
  const projectName = agentProjectNameInput.value.trim();
  const idea = agentIdeaInput.value.trim();
  if (!projectName) {
    setMessage("请先填写 Agent 项目名称。", "error");
    return;
  }
  if (!idea) {
    setMessage("请先填写一句话创意，自动试写会在项目缺失时初始化设定文件。", "error");
    return;
  }
  if (startChapterNo < 1 || endChapterNo < startChapterNo) {
    setMessage("Agent 自动试写范围不合法。", "error");
    return;
  }
  setMessage(`正在提交 Agent 自动试写任务：第 ${startChapterNo}-${endChapterNo} 章...`);
  setBusy(true);
  try {
    const queuedRun = await request("/api/v1/agent/pipeline/run", {
      method: "POST",
      body: JSON.stringify({
        project_name: projectName,
        idea,
        start_chapter_no: startChapterNo,
        end_chapter_no: endChapterNo,
        optimize_project_docs: true,
        project_doc_rounds: 1,
        rounds: Number(agentOptimizeRoundsInput.value || 3),
        feedback: agentOptimizeFeedbackInput.value.trim() || null,
        continue_on_error: true,
        concurrency: Number(agentOptimizeConcurrencyInput.value || 1),
        retries: Number(agentOptimizeRetriesInput.value || 0),
      }),
    });
    await refreshQueuedAgentOptimization(projectName, queuedRun, `Agent 自动试写任务已提交，Run ID：${queuedRun.run_id || "-"}。会自动初始化、生成缺失章节并优化。`);
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

exportAgentProjectButton.addEventListener("click", () => {
  const projectName = agentProjectNameInput.value.trim();
  if (!projectName) {
    setMessage("请先填写 Agent 项目名称。", "error");
    return;
  }
  downloadUrl(`/api/v1/agent/projects/${encodeURIComponent(projectName)}/export`);
  setMessage("已开始批量导出 Agent 项目 ZIP。", "success");
});

agentReviseChapterButton.addEventListener("click", async () => {
  if (!(await guardAgentGeneration(["writer", "reviewer"]))) return;
  if (!agentReviseFeedbackInput.value.trim()) {
    setMessage("请先填写 Agent 章节修改要求。", "error");
    return;
  }
  setMessage("正在根据审查和要求修订 Agent 章节...");
  setBusy(true);
  try {
    const chapterNo = Number(agentChapterNoInput.value || 1);
    const data = await request("/api/v1/agent/chapters/revise", {
      method: "POST",
      body: JSON.stringify({
        project_name: agentProjectNameInput.value,
        chapter_no: chapterNo,
        feedback: agentReviseFeedbackInput.value,
        base_file: agentReviseBaseFileInput.value.trim() || null,
        review_file: agentReviseReviewFileInput.value.trim() || null,
        run_review: true,
      }),
      timeoutMs: AGENT_SYNC_TIMEOUT_MS,
      timeoutMessage: "Agent 章节修订超时。当前操作需要等待模型完整返回修订章节与审查结果，请稍后重试，或检查模型响应速度与网络连接。",
    });
    if (data.final_content) {
      agentSummary.textContent = `Agent 第 ${data.chapter_no} 章 · 已修订`;
      renderAgentReader(data.final_content, data.chapter_no);
    } else {
      renderAgentPreview("Agent 修订结果", pretty(data), "修订结果");
    }
    await fetchAgentFiles(agentProjectNameInput.value, true);
    await fetchAgentChapterDetails(agentProjectNameInput.value, chapterNo, true);
    saveState();
    setMessage("Agent 章节已根据要求修订。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

agentOptimizeChapterButton.addEventListener("click", async () => {
  if (!(await guardAgentGeneration(["writer", "reviewer"]))) return;
  const projectName = agentProjectNameInput.value.trim();
  const chapterNo = Number(agentChapterNoInput.value || 1);
  if (!projectName) {
    setMessage("请先填写 Agent 项目名称。", "error");
    return;
  }
  setMessage(`正在提交 Agent 第 ${chapterNo} 章多轮优化任务...`);
  setBusy(true);
  try {
    const queuedRun = await request("/api/v1/agent/chapters/optimize", {
      method: "POST",
      body: JSON.stringify({
        project_name: projectName,
        chapter_no: chapterNo,
        rounds: Number(agentOptimizeRoundsInput.value || 3),
        feedback: agentOptimizeFeedbackInput.value.trim() || null,
        base_file: agentReviseBaseFileInput.value.trim() || null,
        review_file: agentReviseReviewFileInput.value.trim() || null,
        skip_generate_if_missing: false,
        retries: Number(agentOptimizeRetriesInput.value || 0),
      }),
    });
    await refreshQueuedAgentOptimization(projectName, queuedRun, `Agent 第 ${chapterNo} 章优化任务已提交，Run ID：${queuedRun.run_id || "-"}。可在“Agent 审查详情”查看进度。`);
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

agentOptimizeRangeButton.addEventListener("click", async () => {
  if (!(await guardAgentGeneration(["writer", "reviewer"]))) return;
  const projectName = agentProjectNameInput.value.trim();
  const startChapterNo = Number(agentRangeStartInput.value || 1);
  const endChapterNo = Number(agentRangeEndInput.value || startChapterNo);
  if (!projectName) {
    setMessage("请先填写 Agent 项目名称。", "error");
    return;
  }
  if (startChapterNo < 1 || endChapterNo < startChapterNo) {
    setMessage("Agent 优化范围不合法。", "error");
    return;
  }
  setMessage(`正在提交 Agent 第 ${startChapterNo}-${endChapterNo} 章优化任务...`);
  setBusy(true);
  try {
    const queuedRun = await request("/api/v1/agent/chapters/optimize-range", {
      method: "POST",
      body: JSON.stringify({
        project_name: projectName,
        start_chapter_no: startChapterNo,
        end_chapter_no: endChapterNo,
        rounds: Number(agentOptimizeRoundsInput.value || 3),
        feedback: agentOptimizeFeedbackInput.value.trim() || null,
        skip_generate_if_missing: false,
        continue_on_error: true,
        concurrency: Number(agentOptimizeConcurrencyInput.value || 1),
        retries: Number(agentOptimizeRetriesInput.value || 0),
      }),
    });
    await refreshQueuedAgentOptimization(projectName, queuedRun, `Agent 第 ${startChapterNo}-${endChapterNo} 章范围优化任务已提交，Run ID：${queuedRun.run_id || "-"}。可在“Agent 审查详情”查看进度。`);
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

agentResumeRunButton.addEventListener("click", async () => {
  if (!(await guardAgentGeneration(["writer", "reviewer"]))) return;
  const projectName = agentProjectNameInput.value.trim();
  const runId = agentResumeRunIdInput.value.trim();
  if (!projectName) {
    setMessage("请先填写 Agent 项目名称。", "error");
    return;
  }
  if (!runId) {
    setMessage("请先填写要恢复的 Run ID。", "error");
    return;
  }
  setMessage(`正在恢复优化任务 ${runId}...`);
  setBusy(true);
  try {
    const queuedRun = await request("/api/v1/agent/runs/resume", {
      method: "POST",
      body: JSON.stringify({
        project_name: projectName,
        run_id: runId,
        rounds: Number(agentOptimizeRoundsInput.value || 3),
        feedback: agentOptimizeFeedbackInput.value.trim() || null,
        continue_on_error: true,
        concurrency: Number(agentOptimizeConcurrencyInput.value || 1),
        retries: Number(agentOptimizeRetriesInput.value || 0),
      }),
    });
    agentResumeRunIdInput.value = queuedRun.run_id || runId;
    renderAgentOptimizationRun(queuedRun);
    startAgentRunsAutoRefresh();
    const run = await waitForAgentOperationRun(projectName, queuedRun.run_id);
    await fetchAgentFiles(projectName, true);
    await openOptimizedChapterIfReady(projectName, run);
    saveState();
    setMessage(run.status === "completed" ? `恢复任务 ${runId} 已完成。` : `恢复任务 ${runId} 失败。`, run.status === "completed" ? "success" : "error");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

agentListRunsButton.addEventListener("click", async () => {
  const projectName = agentProjectNameInput.value.trim();
  if (!projectName) {
    setMessage("请先填写 Agent 项目名称。", "error");
    return;
  }
  setMessage("正在读取 Agent 运行记录...");
  setBusy(true);
  try {
    const data = await fetchAgentRuns(projectName);
    renderAgentRunList(data.runs || []);
    startAgentRunsAutoRefresh();
    saveState();
    setMessage("Agent 运行记录已加载。", "success");
  } finally {
    setBusy(false);
  }
});

agentListFilesButton.addEventListener("click", async () => {
  setMessage("正在读取 Agent 项目文件...");
  setBusy(true);
  try {
    await fetchAgentFiles(agentProjectNameInput.value);
    await fetchAgentChapterDetails(agentProjectNameInput.value, Number(agentChapterNoInput.value || 1), true);
  } finally {
    setBusy(false);
  }
});

agentResetProjectButton.addEventListener("click", async () => {
  setMessage("正在重置 Agent 项目生成物...");
  setBusy(true);
  try {
    const data = await request(`/api/v1/agent/projects/${encodeURIComponent(agentProjectNameInput.value)}/reset`, { method: "POST" });
    renderAgentFiles([]);
    renderAgentReviews([]);
    renderAgentPreview("Agent 项目已重置", pretty(data), "重置结果");
    agentSummary.textContent = "项目已重置";
    saveState();
    setMessage("Agent 项目已重置，可重新生成。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

agentFilesList.addEventListener("click", async (event) => {
  const previewTarget = event.target.closest("[data-agent-file-preview]");
  const baseTarget = event.target.closest("[data-agent-base-file]");
  const reviewTarget = event.target.closest("[data-agent-review-file]");
  const openChapterTarget = event.target.closest("[data-agent-open-chapter]");

  if (openChapterTarget) {
    await openAgentChapter(agentProjectNameInput.value, Number(openChapterTarget.dataset.agentOpenChapter));
    return;
  }

  if (baseTarget) {
    agentReviseBaseFileInput.value = baseTarget.dataset.agentBaseFile;
    saveState();
    setMessage(`已设为修订基准: ${baseTarget.dataset.agentBaseFile}`, "success");
    return;
  }

  if (reviewTarget) {
    agentReviseReviewFileInput.value = reviewTarget.dataset.agentReviewFile;
    saveState();
    setMessage(`已设为审查参考: ${reviewTarget.dataset.agentReviewFile}`, "success");
    return;
  }

  if (!previewTarget) return;
  setMessage(`正在预览 Agent 文件 ${previewTarget.dataset.agentFilePreview}...`);
  setBusy(true);
  try {
    await previewAgentFile(agentProjectNameInput.value, previewTarget.dataset.agentFilePreview);
  } finally {
    setBusy(false);
  }
});

agentReviewList.addEventListener("click", async (event) => {
  const openRunTarget = event.target.closest("[data-agent-open-run]");
  if (openRunTarget) {
    setMessage(`正在读取运行 ${openRunTarget.dataset.agentOpenRun}...`);
    setBusy(true);
    try {
      const run = await fetchAgentRun(agentProjectNameInput.value, openRunTarget.dataset.agentOpenRun);
      if (isAgentOptimizationRun(run)) {
        renderAgentOptimizationRun(run);
        await openOptimizedChapterIfReady(agentProjectNameInput.value, run);
      } else {
        renderAgentRun(run);
      }
      agentResumeRunIdInput.value = run.run_id || "";
      saveState();
    } finally {
      setBusy(false);
    }
    return;
  }
  const fillRunTarget = event.target.closest("[data-agent-fill-run-id]");
  if (fillRunTarget) {
    agentResumeRunIdInput.value = fillRunTarget.dataset.agentFillRunId;
    saveState();
    setMessage(`已填入恢复 Run ID: ${fillRunTarget.dataset.agentFillRunId}`, "success");
    return;
  }
  const openChapterTarget = event.target.closest("[data-agent-open-chapter]");
  if (openChapterTarget) {
    await openAgentChapter(agentProjectNameInput.value, Number(openChapterTarget.dataset.agentOpenChapter));
    return;
  }
  const previewTarget = event.target.closest("[data-agent-file-preview]");
  if (previewTarget) {
    setMessage(`正在预览 Agent 文件 ${previewTarget.dataset.agentFilePreview}...`);
    setBusy(true);
    try {
      await previewAgentFile(agentProjectNameInput.value, previewTarget.dataset.agentFilePreview);
    } finally {
      setBusy(false);
    }
    return;
  }
  const target = event.target.closest("[data-agent-review-file]");
  if (!target) return;
  agentReviseReviewFileInput.value = target.dataset.agentReviewFile;
  saveState();
  setMessage(`已设为审查参考: ${target.dataset.agentReviewFile}`, "success");
});

readerExportButton.addEventListener("click", () => {
  try {
    const format = readerExportFormatInput.value || "markdown";
    const exportFile = buildReadableExport(format);
    const filename = `${slugifyFilename(readerExportTitleInput.value || currentReadableDocument?.filename || "agent-document")}.${exportFile.extension}`;
    downloadTextFile(filename, exportFile.content, exportFile.mime);
    saveState();
    setMessage(`已导出阅读文档: ${filename}`, "success");
  } catch (error) {
    setMessage(error.message, "error");
  }
});

chapterExportButton?.addEventListener("click", () => {
  try {
    const format = chapterExportFormatInput?.value || "markdown";
    const exportFile = buildReadableExport(format);
    const filename = `${slugifyFilename(chapterExportTitleInput?.value || currentReadableDocument?.filename || "chapter")}.${exportFile.extension}`;
    downloadTextFile(filename, exportFile.content, exportFile.mime);
    saveState();
    setMessage(`已导出正式章节: ${filename}`, "success");
  } catch (error) {
    setMessage(error.message, "error");
  }
});

chapterTtsToggleButton?.addEventListener("click", toggleTts);
chapterTtsStopButton?.addEventListener("click", () => {
  stopTts();
});

agentAdoptFormalButton.addEventListener("click", async () => {
  if (!(await guardGeneration())) return;
  const projectId = Number(projectIdInput.value || outlineProjectIdInput.value);
  const projectName = agentProjectNameInput.value.trim();
  const chapterNo = Number(currentAgentChapterNo || agentChapterNoInput.value || 0);
  if (!projectId) {
    setMessage("请先创建或读取正式项目，并确认项目 ID。", "error");
    return;
  }
  if (!projectName) {
    setMessage("请先填写 Agent 项目名称。", "error");
    return;
  }
  if (!chapterNo) {
    setMessage("请先打开一个 Agent 章节。", "error");
    return;
  }
  if (!window.confirm(`确认将 Agent 第 ${chapterNo} 章送入正式章节链路？系统会重新校验并创建正式章节版本。`)) {
    return;
  }
  setMessage(`正在将 Agent 第 ${chapterNo} 章采纳到正式章节链路...`);
  setBusy(true);
  try {
    const data = await request("/api/v1/chapters/adopt-agent", {
      method: "POST",
      body: JSON.stringify({
        project_id: projectId,
        project_name: projectName,
        chapter_no: chapterNo,
        feedback: agentOptimizeFeedbackInput.value.trim() || null,
      }),
      timeoutMs: FORMAL_CHAPTER_TIMEOUT_MS,
      timeoutMessage: `采纳正式章节超时。第 ${chapterNo} 章需要等待正式校验链路完成，请稍后重试，或检查模型响应速度与网络连接。`,
    });
    chapterIdInput.value = data.id;
    chapterNoInput.value = data.chapter_no;
    chapterSummary.textContent = `第 ${data.chapter_no} 章 · 已采纳正式链路`;
    setWorkflowState({ formalReady: true });
    hideDraftReviewPanel();
    showFormalReviseSection();
    renderReader(data);
    renderChapterReview(data);
    updateSidebarChapterInfo(data);
    await fetchChapterHistory(projectId, true);
    await refreshDeliveryStatus(true);
    showTab("chapter");
    saveState();
    setMessage("Agent 试写稿已通过正式校验并进入正式章节，已切换到正式章节视图。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

readerTtsToggleButton.addEventListener("click", toggleTts);
readerTtsStopButton.addEventListener("click", () => {
  stopTts();
  setMessage("已停止朗读。", "success");
});

agentSummary.addEventListener("click", async (event) => {
  const target = event.target.closest("[data-agent-open-chapter]");
  if (!target) return;
  await openAgentChapter(agentProjectNameInput.value, Number(target.dataset.agentOpenChapter));
});

agentLatestReview.addEventListener("click", (event) => {
  const target = event.target.closest("[data-agent-review-file]");
  if (!target) return;
  agentReviseReviewFileInput.value = target.dataset.agentReviewFile;
  saveState();
  setMessage(`已设为审查参考: ${target.dataset.agentReviewFile}`, "success");
});

resetProjectButton.addEventListener("click", async () => {
  const projectId = Number(projectIdInput.value);
  if (!projectId) {
    setMessage("请先填写当前项目 ID。", "error");
    return;
  }
  setMessage("正在清空当前小说的总纲、章节、记忆和运行日志...");
  setBusy(true);
  try {
    const result = await request(`/api/v1/projects/${projectId}/reset`, { method: "POST" });
    outlineSummary.textContent = "未生成";
    chapterSummary.textContent = "未生成";
    agentSummary.textContent = "未生成";
    projectOutput.textContent = pretty(result);
    outlineOutput.textContent = "等待操作...";
    outlineChangeSummary.className = "history-empty";
    outlineChangeSummary.textContent = "生成或调整总纲后，这里显示 AI 审查建议和变更摘要。";
    chapterIdInput.value = "";
    resetReader();
    renderHistory([]);
    saveState();
    setMessage(
      `已清空项目 ${projectId}：总纲 ${result.outlines_deleted}、章节 ${result.chapters_deleted}、记忆 ${result.memories_deleted}、日志 ${result.run_logs_deleted}`,
      "success",
    );
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

loadModelSettingButton.addEventListener("click", async () => {
  setMessage("正在刷新模型配置...");
  setBusy(true);
  try {
    await fetchModelProfiles();
  } finally {
    setBusy(false);
  }
});

saveModelSettingButton.addEventListener("click", async () => {
  const profileId = modelProfileIdInput.value;
  const createNewProfile = !profileId || hasModelIdentityChanged();
  const provider = cleanProvider(modelProviderInput.value);
  const profileName = cleanModelText(modelProfileNameInput.value) || `${provider}-${cleanModelText(modelNameInput.value)}`;
  const modelName = cleanModelText(modelNameInput.value);
  const baseUrl = cleanModelText(modelBaseUrlInput.value);
  if (!modelName || !baseUrl) {
    setMessage("模型名称和 Base URL 不能为空。", "error");
    return;
  }
  modelProviderInput.value = provider;
  modelProfileNameInput.value = profileName;
  modelNameInput.value = modelName;
  modelBaseUrlInput.value = baseUrl;
  const payload = {
    name: createNewProfile ? modelProfileNameForCreate() : modelProfileNameInput.value,
    provider,
    api_key: modelApiKeyInput.value || null,
    base_url: baseUrl,
    model_name: modelName,
    temperature: cleanModelText(modelTemperatureInput.value) || "0.7",
    max_tokens: Number(modelMaxTokensInput.value || 3000),
    mock_llm: modelMockLlmInput.value === "true",
    is_active: true,
  };
  setMessage(createNewProfile ? "正在创建新的模型配置..." : "正在更新模型配置...");
  setBusy(true);
  try {
    if (!createNewProfile) {
      await request(`/api/v1/settings/llm-profiles/${profileId}`, { method: "PUT", body: JSON.stringify(payload) });
    } else {
      payload.api_key = modelApiKeyInput.value || "";
      if (profileId && !modelApiKeyInput.value) {
        payload.source_profile_id = Number(profileId);
      }
      await request("/api/v1/settings/llm-profiles", { method: "POST", body: JSON.stringify(payload) });
    }
    await fetchModelProfiles(true);
    await fetchModelStatus(true);
    saveState();
    setMessage(createNewProfile ? "已创建新的模型配置，原配置已保留。" : "模型配置已保存。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

testModelConnectionButton.addEventListener("click", async () => {
  setMessage("正在测试模型连接...");
  setBusy(true);
  try {
    const provider = cleanProvider(modelProviderInput.value);
    const modelName = cleanModelText(modelNameInput.value);
    const baseUrl = cleanModelText(modelBaseUrlInput.value);
    modelProviderInput.value = provider;
    modelNameInput.value = modelName;
    modelBaseUrlInput.value = baseUrl;
    const result = await request("/api/v1/settings/llm-profiles/test", {
      method: "POST",
      body: JSON.stringify({
        provider,
        api_key: modelApiKeyInput.value,
        base_url: baseUrl,
        model_name: modelName,
        temperature: cleanModelText(modelTemperatureInput.value) || "0.7",
        max_tokens: Number(modelMaxTokensInput.value || 3000),
        mock_llm: modelMockLlmInput.value === "true",
      }),
    });
    await fetchModelStatus(true);
    setMessage(`连接测试成功: ${result.provider} / ${result.model_name}`, "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

newModelProfileButton.addEventListener("click", () => {
  resetModelProfileForm();
  saveState();
  setMessage("已切换到新建配置模式。", "success");
});

deleteModelProfileButton.addEventListener("click", async () => {
  if (!modelProfileIdInput.value) {
    setMessage("请先选择一个要删除的配置。", "error");
    return;
  }
  setMessage("正在删除模型配置...");
  setBusy(true);
  try {
    await request(`/api/v1/settings/llm-profiles/${modelProfileIdInput.value}`, { method: "DELETE" });
    resetModelProfileForm();
    await fetchModelProfiles(true);
    setMessage("模型配置已删除。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

saveRoleBindingsButton.addEventListener("click", async () => {
  setMessage("正在保存职责模型分配...");
  setBusy(true);
  try {
    const payload = {
      outline: outlineRoleProfileInput.value ? Number(outlineRoleProfileInput.value) : null,
      writer: writerRoleProfileInput.value ? Number(writerRoleProfileInput.value) : null,
      reviewer: reviewerRoleProfileInput.value ? Number(reviewerRoleProfileInput.value) : null,
    };
    const data = await request("/api/v1/settings/llm-role-bindings", { method: "PUT", body: JSON.stringify(payload) });
    renderRoleProfileOptions(data.bindings || {});
    renderRoleStatuses(data.roles || []);
    saveState();
    setMessage("职责模型分配已保存。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

refreshKnowledgeButton.addEventListener("click", async () => {
  setMessage("正在刷新知识库...");
  setBusy(true);
  try {
    await fetchKnowledgeList();
    setMessage("知识库已刷新。", "success");
  } finally {
    setBusy(false);
  }
});

applyKnowledgeFilterButton.addEventListener("click", async () => {
  setMessage("正在应用知识库筛选...");
  setBusy(true);
  try {
    await fetchKnowledgeList();
    setMessage("知识库筛选已更新。", "success");
  } finally {
    setBusy(false);
  }
});

cleanupKnowledgeLegacyButton.addEventListener("click", async () => {
  setMessage("正在清理旧知识库数据...");
  setBusy(true);
  try {
    const result = await request("/api/v1/knowledge/novels/cleanup-legacy", { method: "POST" });
    await fetchKnowledgeList(true);
    setMessage(`已清理 ${result.deleted_count} 条旧数据。`, "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

scanKnowledgePathButton.addEventListener("click", async () => {
  setMessage("正在扫描路径...");
  setBusy(true);
  try {
    const records = await request("/api/v1/knowledge/novels/scan", {
      method: "POST",
      body: JSON.stringify({ path: knowledgePathInput.value }),
    });
    renderKnowledgeScanList(records);
    saveState();
    setMessage(`扫描完成，发现 ${records.length} 个候选文件。`, "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

uploadKnowledgeFileButton.addEventListener("click", async () => {
  if (!knowledgeFileInput.files.length) {
    setMessage("请先选择一个小说文件。", "error");
    return;
  }
  setMessage("正在导入文件...");
  setBusy(true);
  try {
    const result = await uploadRequest("/api/v1/knowledge/novels/upload-files", knowledgeFileInput.files);
    renderKnowledgeScanList(result.records.map((record) => ({ name: record.title, path: record.source, file_type: record.genre, size_bytes: record.content.length })));
    await fetchKnowledgeList(true);
    setMessage(`文件导入完成，共导入 ${result.imported_count} 个。`, "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

uploadKnowledgeFolderButton.addEventListener("click", async () => {
  if (!knowledgeFolderInput.files.length) {
    setMessage("请先选择一个小说文件夹。", "error");
    return;
  }
  setMessage("正在导入文件夹...");
  setBusy(true);
  try {
    const result = await uploadRequest("/api/v1/knowledge/novels/upload-folder", knowledgeFolderInput.files);
    renderKnowledgeScanList(result.records.map((record) => ({ name: record.title, path: record.source, file_type: record.genre, size_bytes: record.content.length })));
    await fetchKnowledgeList(true);
    setMessage(`文件夹导入完成，共导入 ${result.imported_count} 个，跳过 ${result.skipped_count} 个。`, "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

chapterHistory.addEventListener("click", async (event) => {
  const target = event.target.closest("[data-chapter-id]");
  if (!target) return;
  setMessage(`正在读取章节 ${target.dataset.chapterId}...`);
  setBusy(true);
  try {
    await loadChapterById(Number(target.dataset.chapterId));
  } finally {
    setBusy(false);
  }
});

chapterSwitcherInput.addEventListener("change", async () => {
  const chapterId = Number(chapterSwitcherInput.value);
  if (!chapterId) {
    saveState();
    return;
  }
  setMessage(`正在切换到章节 ${chapterId}...`);
  setBusy(true);
  try {
    await loadChapterById(chapterId);
  } finally {
    setBusy(false);
  }
});

agentChapterSwitcherInput.addEventListener("change", async () => {
  const chapterNo = Number(agentChapterSwitcherInput.value);
  if (!chapterNo) {
    saveState();
    return;
  }
  await openAgentChapter(agentProjectNameInput.value, chapterNo);
});

knowledgeList.addEventListener("click", async (event) => {
  const target = event.target.closest("[data-knowledge-id]");
  if (!target) return;
  setMessage(`正在删除知识库记录 ${target.dataset.knowledgeId}...`);
  setBusy(true);
  try {
    await request(`/api/v1/knowledge/novels/${target.dataset.knowledgeId}`, { method: "DELETE" });
    await fetchKnowledgeList(true);
    setMessage("知识库记录已删除。", "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    setBusy(false);
  }
});

modelProfileList.addEventListener("click", async (event) => {
  const deleteTarget = event.target.closest("[data-profile-delete]");
  if (deleteTarget) {
    const profileId = deleteTarget.dataset.profileDelete;
    if (!window.confirm("确认删除这个模型配置？如果删除当前激活配置，系统会自动切换到其他配置。")) {
      return;
    }
    setBusy(true);
    try {
      await request(`/api/v1/settings/llm-profiles/${profileId}`, { method: "DELETE" });
      if (modelProfileIdInput.value === profileId) {
        resetModelProfileForm();
      }
      await fetchModelProfiles(true);
      await fetchModelStatus(true);
      setMessage("模型配置已删除。", "success");
    } catch (error) {
      setMessage(error.message, "error");
    } finally {
      setBusy(false);
    }
    return;
  }

  const editTarget = event.target.closest("[data-profile-edit]");
  if (editTarget) {
    setBusy(true);
    try {
      const profile = await request(`/api/v1/settings/llm-profiles/${editTarget.dataset.profileEdit}`);
      fillModelProfileForm(profile);
      saveState();
      setMessage("模型配置已载入表单。", "success");
    } catch (error) {
      setMessage(error.message, "error");
    } finally {
      setBusy(false);
    }
    return;
  }

  const activateTarget = event.target.closest("[data-profile-activate]");
  if (activateTarget) {
    setBusy(true);
    try {
      await request(`/api/v1/settings/llm-profiles/${activateTarget.dataset.profileActivate}/activate`, { method: "POST" });
      await fetchModelProfiles(true);
      await fetchModelStatus(true);
      setMessage("模型配置已激活，后续请求立即生效。", "success");
    } catch (error) {
      setMessage(error.message, "error");
    } finally {
      setBusy(false);
    }
  }
});

clearOutputButton?.addEventListener("click", () => {
  projectOutput.textContent = "等待操作...";
  outlineOutput.textContent = "等待操作...";
  agentOutput.textContent = "等待操作...";
  currentReadableDocument = null;
  stopTts();
  readerExportTitleInput.value = "";
  messageNode.textContent = "";
  statusBadge.textContent = "就绪";
  projectSummary.textContent = "未创建";
  outlineSummary.textContent = "未生成";
  chapterSummary.textContent = "未生成";
  agentSummary.textContent = "未生成";
  chapterIdInput.value = "";
  chapterReviseFeedbackInput.value = "";
  chapterSwitcherInput.innerHTML = `<option value="">读取项目后显示章节</option>`;
  chapterSwitcherInput.value = "";
  agentChapterSwitcherInput.innerHTML = `<option value="">刷新文件后显示章节</option>`;
  agentChapterSwitcherInput.value = "";
  knowledgePathInput.value = "";
  resetReader();
  agentReader.className = "reader-empty";
  agentReader.textContent = "生成 Agent 章节或预览文件后，将在这里显示正文或文件内容。";
  agentOutput.hidden = true;
  outlineChangeSummary.className = "history-empty";
  outlineChangeSummary.textContent = "生成或调整总纲后，这里显示 AI 审查建议和变更摘要。";
  chapterHistory.className = "history-empty";
  chapterHistory.textContent = "读取项目后，可查看最近章节记录。";
  knowledgeList.className = "history-empty";
  knowledgeList.textContent = "点击“刷新知识库”后显示已录入小说。";
  knowledgeScanList.className = "history-empty";
  knowledgeScanList.textContent = "扫描文件夹或路径后，这里会列出可导入的小说文件。";
  agentReviewList.className = "history-empty";
  agentReviewList.textContent = "生成 Agent 章节后，这里会显示每轮修订原因。";
  resetState();
});

projectIdInput.addEventListener("input", saveState);
chapterNoInput.addEventListener("input", saveState);
chapterSwitcherInput.addEventListener("change", saveState);
chapterRangeStartInput.addEventListener("input", saveState);
chapterRangeEndInput.addEventListener("input", saveState);
chapterIdInput.addEventListener("input", saveState);
chapterReviseFeedbackInput.addEventListener("input", saveState);
knowledgePathInput.addEventListener("input", saveState);
knowledgeQueryInput.addEventListener("input", saveState);
knowledgeFileTypeInput.addEventListener("change", saveState);
agentProjectNameInput.addEventListener("input", () => {
  saveState();
  if (!agentProjectNameInput.value.trim()) {
    stopAgentRunsAutoRefresh();
    return;
  }
  refreshAgentRunsIfNeeded(true);
});
agentIdeaInput.addEventListener("input", saveState);
agentChapterSwitcherInput.addEventListener("change", saveState);
agentChapterNoInput.addEventListener("input", saveState);
agentRangeStartInput.addEventListener("input", saveState);
agentRangeEndInput.addEventListener("input", saveState);
agentReviseBaseFileInput.addEventListener("input", saveState);
agentReviseReviewFileInput.addEventListener("input", saveState);
agentReviseFeedbackInput.addEventListener("input", saveState);
readerExportTitleInput.addEventListener("input", saveState);
readerExportFormatInput.addEventListener("change", saveState);
outlineProjectIdInput.addEventListener("input", saveState);
outlineReviseFeedbackInput.addEventListener("input", saveState);
[outlineRoleProfileInput, writerRoleProfileInput, reviewerRoleProfileInput].forEach((node) => {
  node.addEventListener("change", saveState);
});
tabButtons.forEach((button) => button.addEventListener("click", () => activateTab(button.dataset.tabTarget)));
modelProviderInput.addEventListener("change", () => {
  applyProviderDefaults(true);
  saveState();
});
projectForm.addEventListener("input", saveState);
[modelProfileNameInput, modelProviderInput, modelNameInput, modelApiKeyInput, modelBaseUrlInput, modelTemperatureInput, modelMaxTokensInput, modelMockLlmInput].forEach((node) => {
  node.addEventListener("input", saveState);
  node.addEventListener("change", saveState);
});

(function initTheme() {
  const saved = localStorage.getItem(`${STORAGE_KEY}-theme`);
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  const theme = saved || (prefersDark ? "dark" : "dark");
  document.documentElement.setAttribute("data-theme", theme);
  updateThemeToggleIcon(theme);
})();

function updateThemeToggleIcon(theme) {
  const btn = document.querySelector("#theme-toggle");
  if (btn) btn.textContent = theme === "dark" ? "🌙" : "☀️";
}

document.querySelector("#theme-toggle")?.addEventListener("click", () => {
  const current = document.documentElement.getAttribute("data-theme") || "dark";
  const next = current === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem(`${STORAGE_KEY}-theme`, next);
  updateThemeToggleIcon(next);
});

function showLoading() {
  document.querySelector("#loading-overlay")?.classList.add("active");
}

function hideLoading() {
  document.querySelector("#loading-overlay")?.classList.remove("active");
}

restoreState();
const pendingOutlineRun = getPendingOutlineRun();
if (pendingOutlineRun) {
  fetchOutlineRun(pendingOutlineRun.projectTitle, pendingOutlineRun.runId).then((run) => {
    if (run.status === "failed") {
      setPendingOutlineRun(null);
      renderOutlineRunSummary(run);
      setMessage(`上次总纲任务已失败：${run.error?.message || "未知错误"}。请重新提交。`, "error");
    } else if (run.status === "completed") {
      setPendingOutlineRun(null);
      const outline = run.result?.outline;
      if (outline) {
        currentOutline = outline;
        outlineSummary.textContent = `v${outline.version} · 已完成`;
        setWorkflowState({ outlineReady: true });
        outlineOutput.textContent = pretty(outline);
        renderOutlineChangeSummary(outline);
        saveState();
        setMessage("已恢复上次总纲任务结果。", "success");
      }
    } else {
      waitForOutlineRun(pendingOutlineRun).then((data) => {
        currentOutline = data;
        outlineSummary.textContent = `v${data.version} · 已完成`;
        setWorkflowState({ outlineReady: true });
        outlineOutput.textContent = pretty(data);
        renderOutlineChangeSummary(data);
        saveState();
        setMessage("已恢复并完成上次总纲任务。", "success");
      }).catch((error) => {
        setMessage(error.message, "error");
      });
    }
  }).catch((error) => {
    setPendingOutlineRun(null);
    setMessage(`上次总纲任务无法查询：${error.message}`, "error");
  });
}
activateTab(localStorage.getItem(`${STORAGE_KEY}-active-tab`) || "project");
applyProviderDefaults(false);
updateModelStatusCard(null);
fetchModelProfiles(true);
fetchKnowledgeList(true);
fetchAgentFiles(agentProjectNameInput.value, true);
if (projectIdInput.value) {
  fetchChapterHistory(Number(projectIdInput.value), true);
}
