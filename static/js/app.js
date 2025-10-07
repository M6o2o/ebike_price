// جافاسكريبت حديث للتفاعلية
document.addEventListener('DOMContentLoaded', function() {
    // تأثيرات للعناوين
    const typewriterElements = document.querySelectorAll('.typewriter');
    typewriterElements.forEach(el => {
        const text = el.textContent;
        el.textContent = '';
        
        let i = 0;
        const typeWriter = () => {
            if (i < text.length) {
                el.textContent += text.charAt(i);
                i++;
                setTimeout(typeWriter, 100);
            }
        };
        
        typeWriter();
    });

    // تأثيرات التمرير
    const observerOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.1
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate__animated', 'animate__fadeInUp');
            }
        });
    }, observerOptions);

    document.querySelectorAll('[data-aos]').forEach(el => {
        observer.observe(el);
    });

    // تفاعلية السلايدرز
    const sliders = document.querySelectorAll('input[type="range"]');
    sliders.forEach(slider => {
        const valueDisplay = document.createElement('span');
        valueDisplay.className = 'slider-value text-purple-300 font-bold';
        valueDisplay.textContent = slider.value;
        slider.parentNode.appendChild(valueDisplay);

        slider.addEventListener('input', function() {
            valueDisplay.textContent = this.value;
            
            // تأثير للقيمة المتغيرة
            valueDisplay.classList.add('text-yellow-300');
            setTimeout(() => {
                valueDisplay.classList.remove('text-yellow-300');
            }, 300);
        });
    });

    // إرسال النموذج بـ AJAX
    const predictionForm = document.getElementById('predictionForm');
    if (predictionForm) {
        predictionForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const submitBtn = this.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            
            // عرض حالة التحميل
            submitBtn.innerHTML = '⏳ جاري التحليل...';
            submitBtn.disabled = true;
            
            fetch(this.action, {
                method: 'POST',
                body: formData
            })
            .then(response => response.text())
            .then(html => {
                // استبدال المحتوى بنتائج جديدة
                document.getElementById('results-container').innerHTML = html;
                
                // التمرير إلى النتائج
                document.getElementById('results-container').scrollIntoView({
                    behavior: 'smooth'
                });
            })
            .catch(error => {
                console.error('Error:', error);
                alert('حدث خطأ أثناء المعالجة');
            })
            .finally(() => {
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
            });
        });
    }
});

// وظائف تفاعلية إضافية
function shareResults() {
    if (navigator.share) {
        navigator.share({
            title: 'نتائج تنبؤ سعر الدراجة الكهربائية',
            text: 'اكتشف السعر المناسب لدراجتك الكهربائية باستخدام ذكاء اصطناعي متقدم',
            url: window.location.href
        })
        .catch(error => {
            console.log('Error sharing:', error);
        });
    } else {
        alert('ميزة المشاركة غير مدعومة في متصفحك');
    }
}

function downloadResults() {
    const results = document.getElementById('results-container').innerHTML;
    const blob = new Blob([results], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = 'نتائج-تنبؤ-سعر-الدراجة.html';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}