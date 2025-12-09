// 全局变量
let currentTaskId = null;
let pollingInterval = null;
let apiKey = null;

// DOM元素
const elements = {
    // 页面区域
    apiKeySection: document.getElementById('apiKeySection'),
    generateSection: document.getElementById('generateSection'),
    progressSection: document.getElementById('progressSection'),
    resultSection: document.getElementById('resultSection'),
    errorSection: document.getElementById('errorSection'),
    loadingOverlay: document.getElementById('loadingOverlay'),

    // API密钥
    apiKeyInput: document.getElementById('apiKey'),
    saveApiKeyBtn: document.getElementById('saveApiKey'),

    // 生成表单
    generateForm: document.getElementById('generateForm'),
    themeSelect: document.getElementById('theme'),
    customThemeGroup: document.getElementById('customThemeGroup'),
    customThemeInput: document.getElementById('customTheme'),
    titleInput: document.getElementById('title'),
    generateBtn: document.getElementById('generateBtn'),

    // 进度
    progressFill: document.getElementById('progressFill'),
    progressText: document.getElementById('progressText'),
    progressMessage: document.getElementById('progressMessage'),
    cancelBtn: document.getElementById('cancelBtn'),

    // 结果
    resultImage: document.getElementById('resultImage'),
    downloadBtn: document.getElementById('downloadBtn'),
    newGenerateBtn: document.getElementById('newGenerateBtn'),
    shareBtn: document.getElementById('shareBtn'),

    // 错误
    errorMessage: document.getElementById('errorMessage'),
    retryBtn: document.getElementById('retryBtn'),
    backBtn: document.getElementById('backBtn'),

    // 其他
    changeApiKeyBtn: document.getElementById('changeApiKey')
};

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // 检查是否已保存API密钥
    const savedApiKey = localStorage.getItem('nano_banana_api_key');
    if (savedApiKey) {
        apiKey = atob(savedApiKey); // 解码Base64
        showGenerateSection();
    } else {
        showApiKeySection();
    }

    // 绑定事件
    bindEvents();
}

function bindEvents() {
    // API密钥相关
    elements.saveApiKeyBtn.addEventListener('click', saveApiKey);
    elements.changeApiKeyBtn.addEventListener('click', showApiKeySection);

    // 生成表单
    elements.generateForm.addEventListener('submit', startGeneration);
    elements.themeSelect.addEventListener('change', handleThemeChange);

    // 进度控制
    elements.cancelBtn.addEventListener('click', cancelGeneration);

    // 结果操作
    elements.newGenerateBtn.addEventListener('click', resetToGenerate);
    elements.shareBtn.addEventListener('click', shareResult);

    // 错误处理
    elements.retryBtn.addEventListener('click', retryGeneration);
    elements.backBtn.addEventListener('click', resetToGenerate);
}

// API密钥管理
function saveApiKey() {
    const key = elements.apiKeyInput.value.trim();
    if (!key) {
        showToast('请输入API密钥', 'error');
        return;
    }

    // Base64编码后存储
    localStorage.setItem('nano_banana_api_key', btoa(key));
    apiKey = key;

    showToast('API密钥已保存', 'success');
    showGenerateSection();
}

function showApiKeySection() {
    hideAllSections();
    elements.apiKeySection.style.display = 'block';
}

function showGenerateSection() {
    hideAllSections();
    elements.generateSection.style.display = 'block';
}

// 主题选择处理
function handleThemeChange() {
    const theme = elements.themeSelect.value;
    if (theme === 'custom') {
        elements.customThemeGroup.style.display = 'block';
        elements.customThemeInput.required = true;
    } else {
        elements.customThemeGroup.style.display = 'none';
        elements.customThemeInput.required = false;
        elements.customThemeInput.value = '';
    }
}

// 开始生成
async function startGeneration(e) {
    e.preventDefault();

    const theme = elements.themeSelect.value === 'custom'
        ? elements.customThemeInput.value.trim()
        : elements.themeSelect.value;

    const title = elements.titleInput.value.trim();

    if (!theme || !title) {
        showToast('请填写完整信息', 'error');
        return;
    }

    try {
        // 显示加载中
        showLoading();

        // 调用生成接口
        const response = await fetch('/api/v1/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                theme: theme,
                title: title,
                api_key: apiKey
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || '生成失败');
        }

        // 保存任务ID并开始轮询
        currentTaskId = data.task_id;
        startPolling();

        // 显示进度
        showProgress();

    } catch (error) {
        console.error('生成失败:', error);
        hideLoading();
        showError(error.message);
    }
}

// 轮询任务状态
function startPolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
    }

    pollingInterval = setInterval(async () => {
        try {
            const response = await fetch(`/api/v1/status/${currentTaskId}`);
            const data = await response.json();

            if (!response.ok) {
                throw new Error('查询状态失败');
            }

            // 更新进度
            updateProgress(data.progress, data.message);

            // 检查是否完成
            if (data.status === 'completed') {
                clearInterval(pollingInterval);
                pollingInterval = null;
                showResult(data.result_url);
            } else if (data.status === 'failed') {
                clearInterval(pollingInterval);
                pollingInterval = null;
                showError(data.error_message || '生成失败');
            }

        } catch (error) {
            console.error('轮询错误:', error);
            clearInterval(pollingInterval);
            pollingInterval = null;
            showError('获取生成状态失败');
        }
    }, 2000); // 每2秒查询一次
}

// 更新进度显示
function updateProgress(progress, message) {
    elements.progressFill.style.width = `${progress}%`;
    elements.progressText.textContent = `${progress}%`;
    elements.progressMessage.textContent = message;
}

// 取消生成
function cancelGeneration() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }

    if (currentTaskId) {
        // 删除任务（清理后端内存）
        fetch(`/api/v1/task/${currentTaskId}`, { method: 'DELETE' })
            .catch(err => console.error('删除任务失败:', err));
    }

    resetToGenerate();
}

// 显示结果
function showResult(imageUrl) {
    hideAllSections();
    elements.resultSection.style.display = 'block';

    // 设置图片
    elements.resultImage.src = imageUrl;
    elements.downloadBtn.href = imageUrl;

    // 更新下载文件名
    const title = elements.titleInput.value.trim();
    const filename = `${title}_识字小报.png`;
    elements.downloadBtn.download = filename;
}

// 分享功能
function shareResult() {
    if (navigator.share) {
        navigator.share({
            title: '儿童识字小报',
            text: '看看我生成的识字小报！',
            url: elements.resultImage.src
        }).catch(err => console.log('分享失败:', err));
    } else {
        // 复制图片链接到剪贴板
        navigator.clipboard.writeText(elements.resultImage.src)
            .then(() => showToast('图片链接已复制到剪贴板', 'success'))
            .catch(() => showToast('复制失败，请手动复制图片链接', 'error'));
    }
}

// 显示错误
function showError(message) {
    hideAllSections();
    elements.errorSection.style.display = 'block';
    elements.errorMessage.textContent = message;
}

// 重试生成
function retryGeneration() {
    elements.generateForm.dispatchEvent(new Event('submit'));
}

// 重置到生成页面
function resetToGenerate() {
    currentTaskId = null;
    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }
    showGenerateSection();
}

// 页面切换
function hideAllSections() {
    elements.apiKeySection.style.display = 'none';
    elements.generateSection.style.display = 'none';
    elements.progressSection.style.display = 'none';
    elements.resultSection.style.display = 'none';
    elements.errorSection.style.display = 'none';
    hideLoading();
}

function showProgress() {
    hideAllSections();
    elements.progressSection.style.display = 'block';
    // 重置进度
    updateProgress(0, '准备中...');
}

// 加载状态
function showLoading() {
    elements.loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    elements.loadingOverlay.style.display = 'none';
}

// Toast提示
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = 'toast show';

    if (type === 'error') {
        toast.style.background = 'rgba(231, 76, 60, 0.9)';
    } else if (type === 'success') {
        toast.style.background = 'rgba(67, 233, 123, 0.9)';
    } else {
        toast.style.background = 'rgba(0, 0, 0, 0.8)';
    }

    setTimeout(() => {
        toast.className = 'toast';
    }, 3000);
}