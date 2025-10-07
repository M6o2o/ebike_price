// ديناميكية تحديث القيم عند تحريك السلايدر
document.addEventListener('DOMContentLoaded', function() {
    // تحديث عرض القيم عند تحريك السلايدرز
    const sliders = document.querySelectorAll('input[type="range"]');
    sliders.forEach(slider => {
        slider.addEventListener('input', function() {
            const label = this.previousElementSibling;
            if (label && label.tagName === 'LABEL') {
                const baseText = label.textContent.split(':')[0];
                label.textContent = `${baseText}: ${this.value}`;
            }
        });
    });

    // تحميل النماذج عند اختيار ماركة
    const brandSelect = document.getElementById('brand');
    if (brandSelect) {
        brandSelect.addEventListener('change', function() {
            const brand = this.value;
            const modelSelect = document.getElementById('model');
            
            if (brand) {
                fetch(`/get_models/${encodeURIComponent(brand)}`)
                    .then(response => response.json())
                    .then(models => {
                        modelSelect.innerHTML = '<option value="">-- اختر الموديل --</option>';
                        models.forEach(model => {
                            modelSelect.innerHTML += `<option value="${model}">${model}</option>`;
                        });
                        modelSelect.disabled = false;
                    })
                    .catch(error => {
                        console.error('Error loading models:', error);
                        modelSelect.innerHTML = '<option value="">خطأ في التحميل</option>';
                    });
            } else {
                modelSelect.innerHTML = '<option value="">-- اختر الماركة أولاً --</option>';
                modelSelect.disabled = true;
            }
        });
    }
});

// تأثيرات بصرية
function animateValue(element, start, end, duration) {
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        element.innerHTML = Math.floor(progress * (end - start) + start).toLocaleString();
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    };
    window.requestAnimationFrame(step);
}

// تطبيق تأثيرات عند تحميل الصفحة
window.addEventListener('load', function() {
    // تأثيرات للبطاقات
    const cards = document.querySelectorAll('.prediction-card, .info-card, .metric-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });

    // تأثيرات للأرقام
    const metrics = document.querySelectorAll('.metric-card h2');
    metrics.forEach(metric => {
        const value = parseInt(metric.textContent.replace(/\D/g, ''));
        if (!isNaN(value)) {
            animateValue(metric, 0, value, 2000);
        }
    });
});