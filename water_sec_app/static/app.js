class WatermarkApp {
    constructor() {
        // DOM элементы
        this.tabAdd = document.getElementById('tab-add');
        this.tabRemove = document.getElementById('tab-remove');
        this.modeAdd = document.getElementById('mode-add');
        this.modeRemove = document.getElementById('mode-remove');
        this.originalPreview = document.getElementById('original-preview');
        this.resultPreview = document.getElementById('result-preview');
        this.noOriginal = document.getElementById('no-original');
        this.noResult = document.getElementById('no-result');
        this.loadingDiv = document.getElementById('loading');
        this.downloadLink = document.getElementById('download-link');
        this.processAddBtn = document.getElementById('process-add');
        this.processRemoveBtn = document.getElementById('process-remove');
        this.originalContainer = document.getElementById('original-container');

        // Элементы управления добавлением
        this.watermarkText = document.getElementById('watermark-text');
        this.watermarkColor = document.getElementById('watermark-color');
        this.fontSize = document.getElementById('font-size');
        this.opacity = document.getElementById('opacity');
        this.position = document.getElementById('position');
        this.rotation = document.getElementById('rotation');
        this.posX = document.getElementById('pos-x');
        this.posY = document.getElementById('pos-y');
        this.customCoordsDiv = document.getElementById('custom-coords');

        // Динамические значения для range
        this.fontSizeValue = document.getElementById('font-size-value');
        this.opacityValue = document.getElementById('opacity-value');
        this.rotationValue = document.getElementById('rotation-value');
        this.colorHex = document.querySelector('.color-hex');

        this.currentFile = null;
        this.resultBlob = null;

        this.init();
    }

    init() {
        this.initTabs();
        this.initFileUploads();
        this.initProcessButtons();
        this.initRangeDisplays();
        this.initPositionSwitch();
        this.initPreviewClick();
    }

    initTabs() {
        this.tabAdd.addEventListener('click', () => this.switchTab('add'));
        this.tabRemove.addEventListener('click', () => this.switchTab('remove'));
    }

    switchTab(mode) {
        const isAdd = mode === 'add';
        this.tabAdd.classList.toggle('active', isAdd);
        this.tabRemove.classList.toggle('active', !isAdd);
        this.modeAdd.classList.toggle('hidden', !isAdd);
        this.modeRemove.classList.toggle('hidden', isAdd);
        this.resetPreviews();
    }

    resetPreviews() {
        this.originalPreview.classList.add('hidden');
        this.resultPreview.classList.add('hidden');
        this.noOriginal.classList.remove('hidden');
        this.noResult.classList.remove('hidden');
        this.downloadLink.classList.add('hidden');
        this.processAddBtn.disabled = true;
        this.processRemoveBtn.disabled = true;
        this.originalPreview.src = '';
        this.resultPreview.src = '';
    }

    initFileUploads() {
        this.setupDragDrop('drop-area-add', 'file-add', 'add');
        this.setupDragDrop('drop-area-remove', 'file-remove', 'remove');
    }

    setupDragDrop(dropAreaId, fileInputId, mode) {
        const dropArea = document.getElementById(dropAreaId);
        const fileInput = document.getElementById(fileInputId);

        dropArea.addEventListener('click', () => fileInput.click());

        ['dragenter', 'dragover'].forEach(eventName => {
            dropArea.addEventListener(eventName, (e) => {
                e.preventDefault();
                dropArea.classList.add('dragover');
            });
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropArea.addEventListener(eventName, () => {
                dropArea.classList.remove('dragover');
            });
        });

        dropArea.addEventListener('drop', (e) => {
            e.preventDefault();
            const files = e.dataTransfer.files;
            if (files.length) {
                fileInput.files = files;
                this.handleFileSelect(files[0], mode);
            }
        });

        fileInput.addEventListener('change', () => {
            if (fileInput.files.length) {
                this.handleFileSelect(fileInput.files[0], mode);
            }
        });
    }

    handleFileSelect(file, mode) {
        if (!file.type.startsWith('image/')) {
            alert('Пожалуйста, выберите изображение.');
            return;
        }
        this.currentFile = file;
        const reader = new FileReader();
        reader.onload = (e) => {
            this.originalPreview.src = e.target.result;
            this.originalPreview.classList.remove('hidden');
            this.noOriginal.classList.add('hidden');
            this.resultPreview.classList.add('hidden');
            this.noResult.classList.remove('hidden');
            this.downloadLink.classList.add('hidden');

            if (mode === 'add') {
                this.processAddBtn.disabled = false;
                this.processRemoveBtn.disabled = true;
            } else {
                this.processRemoveBtn.disabled = false;
                this.processAddBtn.disabled = true;
            }
        };
        reader.readAsDataURL(file);
    }

    initRangeDisplays() {
        this.fontSize.addEventListener('input', () => {
            this.fontSizeValue.textContent = this.fontSize.value + 'px';
        });
        this.opacity.addEventListener('input', () => {
            this.opacityValue.textContent = this.opacity.value;
        });
        this.rotation.addEventListener('input', () => {
            this.rotationValue.textContent = this.rotation.value + '°';
        });
        this.watermarkColor.addEventListener('input', () => {
            this.colorHex.textContent = this.watermarkColor.value;
        });
    }

    initPositionSwitch() {
        this.position.addEventListener('change', () => {
            if (this.position.value === 'custom') {
                this.customCoordsDiv.classList.remove('hidden');
            } else {
                this.customCoordsDiv.classList.add('hidden');
            }
        });
    }

    initPreviewClick() {
        this.originalContainer.addEventListener('click', (e) => {
            if (this.position.value !== 'custom') return;
            const img = this.originalPreview;
            if (!img.src || img.classList.contains('hidden')) return;

            // Получаем координаты клика относительно изображения
            const rect = img.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;

            // Переводим в проценты
            const percentX = (x / rect.width) * 100;
            const percentY = (y / rect.height) * 100;

            this.posX.value = Math.round(Math.min(100, Math.max(0, percentX)));
            this.posY.value = Math.round(Math.min(100, Math.max(0, percentY)));
        });
    }

    initProcessButtons() {
        this.processAddBtn.addEventListener('click', () => this.processAdd());
        this.processRemoveBtn.addEventListener('click', () => this.processRemove());
    }

    async processAdd() {
        if (!this.currentFile) return;
        const formData = new FormData();
        formData.append('image', this.currentFile);
        formData.append('text', this.watermarkText.value);
        formData.append('color', this.watermarkColor.value);
        formData.append('font_size', this.fontSize.value);
        formData.append('opacity', this.opacity.value);
        formData.append('position', this.position.value);
        formData.append('rotation', this.rotation.value);

        if (this.position.value === 'custom') {
            formData.append('pos_x', this.posX.value);
            formData.append('pos_y', this.posY.value);
        }

        await this.sendRequest('/add', formData);
    }

    async processRemove() {
        if (!this.currentFile) return;
        const formData = new FormData();
        formData.append('image', this.currentFile);
        await this.sendRequest('/remove', formData);
    }

    async sendRequest(endpoint, formData) {
        this.loadingDiv.classList.remove('hidden');
        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                body: formData
            });
            if (!response.ok) {
                throw new Error(`Ошибка сервера: ${response.status}`);
            }
            this.resultBlob = await response.blob();
            const url = URL.createObjectURL(this.resultBlob);
            this.resultPreview.src = url;
            this.resultPreview.classList.remove('hidden');
            this.noResult.classList.add('hidden');
            this.downloadLink.href = url;
            this.downloadLink.classList.remove('hidden');
        } catch (error) {
            alert('Ошибка обработки: ' + error.message);
        } finally {
            this.loadingDiv.classList.add('hidden');
        }
    }
}

// Старт приложения
document.addEventListener('DOMContentLoaded', () => {
    new WatermarkApp();
});