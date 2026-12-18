document.addEventListener('DOMContentLoaded', () => {
    // Auto-hide alert messages
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s ease';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 4000);
    });

    // Quick Preview Modal
    const previewModal = document.getElementById('previewModal');
    const modalVideoTitle = document.getElementById('modalVideoTitle');
    const modalVideoPlayer = document.getElementById('modalVideoPlayer');
    const modalVideoDesc = document.getElementById('modalVideoDesc');
    const modalDetailLink = document.getElementById('modalDetailLink');
    const closeModalBtn = document.getElementById('closeModalBtn');
    const closeModalBtnSecondary = document.getElementById('closeModalBtnSecondary');

    function closePreviewModal() {
        if (!previewModal) return;
        previewModal.style.display = 'none';
        if (modalVideoPlayer) {
            modalVideoPlayer.pause();
            modalVideoPlayer.removeAttribute('src');
            modalVideoPlayer.load();
        }
    }

    document.querySelectorAll('.quick-preview-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            if (!previewModal) return;
            modalVideoTitle.textContent = btn.getAttribute('data-title');
            modalVideoPlayer.src = btn.getAttribute('data-url');
            modalVideoDesc.textContent = btn.getAttribute('data-desc');
            modalDetailLink.href = btn.getAttribute('data-detail-url');
            previewModal.style.display = 'flex';
            modalVideoPlayer.play().catch(() => {});
        });
    });

    if (closeModalBtn) closeModalBtn.addEventListener('click', closePreviewModal);
    if (closeModalBtnSecondary) closeModalBtnSecondary.addEventListener('click', closePreviewModal);
    if (previewModal) {
        previewModal.addEventListener('click', (e) => {
            if (e.target === previewModal) closePreviewModal();
        });
    }

    // Local Like Toggle (saved in browser localStorage)
    const likedKey = 'videohub_liked_ids';
    const likedSet = new Set(JSON.parse(localStorage.getItem(likedKey) || '[]'));

    document.querySelectorAll('.like-btn').forEach(btn => {
        const vid = btn.getAttribute('data-like-id');
        const label = btn.querySelector('.like-label');
        if (likedSet.has(vid)) {
            btn.classList.add('liked');
            btn.innerHTML = '&#9829; <span class="like-label">Liked</span>';
        }

        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            if (likedSet.has(vid)) {
                likedSet.delete(vid);
                btn.classList.remove('liked');
                btn.innerHTML = '&#9825; <span class="like-label">Like</span>';
            } else {
                likedSet.add(vid);
                btn.classList.add('liked');
                btn.innerHTML = '&#9829; <span class="like-label">Liked</span>';
            }
            localStorage.setItem(likedKey, JSON.stringify([...likedSet]));
        });
    });

    // Gallery-style multi-select (no checkboxes)
    const toggleSelectBtn = document.getElementById('toggleSelectBtn');
    const deleteSelectedBtn = document.getElementById('deleteSelectedBtn');
    const selectedCountSpan = document.getElementById('selectedCount');
    const galleryGrid = document.getElementById('galleryGrid');
    const bulkDeleteForm = document.getElementById('bulkDeleteForm');
    const hiddenInputsContainer = document.getElementById('hiddenInputsContainer');

    if (toggleSelectBtn && galleryGrid) {
        let selectMode = false;
        const selectedIds = new Set();

        function updateSelectionUI() {
            selectedCountSpan.textContent = selectedIds.size;
            deleteSelectedBtn.style.display = (selectMode && selectedIds.size > 0) ? 'inline-flex' : 'none';
        }

        toggleSelectBtn.addEventListener('click', () => {
            selectMode = !selectMode;
            galleryGrid.classList.toggle('select-mode', selectMode);
            toggleSelectBtn.classList.toggle('active-mode', selectMode);
            toggleSelectBtn.textContent = selectMode ? 'Cancel Selection' : 'Select Multiple';

            if (!selectMode) {
                selectedIds.clear();
                document.querySelectorAll('.video-card.selected-card').forEach(card => {
                    card.classList.remove('selected-card');
                });
            }
            updateSelectionUI();
        });

        galleryGrid.addEventListener('click', (e) => {
            if (!selectMode) return;

            const card = e.target.closest('.video-card');
            if (!card) return;

            e.preventDefault();

            if (!card.classList.contains('own-video')) {
                return;
            }

            const videoId = card.getAttribute('data-video-id');
            if (selectedIds.has(videoId)) {
                selectedIds.delete(videoId);
                card.classList.remove('selected-card');
            } else {
                selectedIds.add(videoId);
                card.classList.add('selected-card');
            }
            updateSelectionUI();
        });

        deleteSelectedBtn.addEventListener('click', () => {
            if (selectedIds.size === 0) return;
            if (!confirm(`Delete ${selectedIds.size} selected video(s)?`)) return;

            hiddenInputsContainer.innerHTML = '';
            selectedIds.forEach(id => {
                const input = document.createElement('input');
                input.type = 'hidden';
                input.name = 'video_ids';
                input.value = id;
                hiddenInputsContainer.appendChild(input);
            });
            bulkDeleteForm.submit();
        });
    }
});