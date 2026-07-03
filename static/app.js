document.getElementById('seoForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    // Elements UI toggles
    const submitBtn = document.getElementById('submitBtn');
    const loading = document.getElementById('loading');
    const placeholderText = document.getElementById('placeholderText');
    const outputContent = document.getElementById('outputContent');

    // Get input values
    const payload = {
        productId: document.getElementById('productId').value,
        brand: document.getElementById('brand').value,
        title: document.getElementById('title').value,
        category: document.getElementById('category').value,
        description: document.getElementById('description').value
    };

    // Update UI states
    submitBtn.disabled = true;
    submitBtn.textContent = 'Analyzing...';
    loading.classList.remove('hidden');
    placeholderText.classList.add('hidden');
    outputContent.classList.add('hidden');

    try {
        const response = await fetch('/generate-seo', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error('Server error encountered during generation.');
        }

        const data = await response.json();

        // Map data safely to DOM elements
        document.getElementById('outProductId').textContent = data.product_id;
        document.getElementById('outKeyphrase').textContent = data.focus_keyphrase;
        document.getElementById('outMetaTitle').textContent = data.meta_title;
        document.getElementById('outMetaDesc').textContent = data.meta_description;
        document.getElementById('outImageNaming').textContent = data.image_naming;

        // Display char count badge for Meta Description optimization validation
        const descLength = data.meta_description.length;
        const countBadge = document.getElementById('charCount');
        countBadge.textContent = `${descLength} chars`;
        countBadge.style.backgroundColor = (descLength >= 140 && descLength <= 160) ? '#16a34a' : '#dc2626';

        // Render dynamic keyword pills
        const keywordsWrap = document.getElementById('outKeywords');
        keywordsWrap.innerHTML = '';
        data.seo_keywords.forEach(keyword => {
            const span = document.createElement('span');
            span.className = 'pill';
            span.textContent = keyword;
            keywordsWrap.appendChild(span);
        });

        // Render dynamic tag pills
        const tagsWrap = document.getElementById('outTags');
        tagsWrap.innerHTML = '';
        data.tags.forEach(tag => {
            const span = document.createElement('span');
            span.className = 'pill';
            span.textContent = tag;
            tagsWrap.appendChild(span);
        });

        // Unhide standard response display container
        outputContent.classList.remove('hidden');

    } catch (error) {
        alert(`Error: ${error.message}`);
        placeholderText.classList.remove('hidden');
    } finally {
        // Reset processing indicators
        loading.classList.add('hidden');
        submitBtn.disabled = false;
        submitBtn.textContent = 'Generate SEO Assets';
    }
});