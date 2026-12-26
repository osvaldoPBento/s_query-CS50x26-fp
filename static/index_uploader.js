const fileInput = document.getElementById('file-upload');
    const uploadForm = document.getElementById('upload-form');
    const btnLabel = document.getElementById('btn-label');

    fileInput.addEventListener('change', function() {
        if (this.files.length > 0) {
            btnLabel.textContent = `Uploading ${this.files.length} file(s)...`;
            uploadForm.submit();
    }
});