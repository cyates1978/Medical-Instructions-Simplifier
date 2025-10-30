document.addEventListener('DOMContentLoaded', () => {
    const medicalTextArea = document.getElementById('medical-text');
    const languageSelect = document.getElementById('language');
    const modelSelect = document.getElementById('model');
    const simplifyBtn = document.getElementById('simplify-btn');
    const outputSection = document.getElementById('output-section');
    const simplifiedOutput = document.getElementById('simplified-output');
    const copyBtn = document.getElementById('copy-btn');
    const speakBtn = document.getElementById('speak-btn');
    const btnText = document.getElementById('btn-text');
    const btnLoading = document.getElementById('btn-loading');

    simplifyBtn.addEventListener('click', async () => {
        const medicalText = medicalTextArea.value.trim();

        if (!medicalText) {
            alert('Please enter medical instructions to simplify.');
            return;
        }

        // Show loading state
        simplifyBtn.disabled = true;
        btnText.style.display = 'none';
        btnLoading.style.display = 'inline-block';
        outputSection.style.display = 'none';

        try {
            const response = await fetch('/api/simplify', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    medical_text: medicalText,
                    language: languageSelect.value,
                    model: modelSelect.value
                })
            });

            if (!response.ok) {
                throw new Error('Failed to simplify instructions');
            }

            const data = await response.json();

            // Display the result
            simplifiedOutput.textContent = data.simplified_text;
            outputSection.style.display = 'block';

            // Scroll to output
            outputSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred while simplifying the instructions. Please try again.');
        } finally {
            // Reset button state
            simplifyBtn.disabled = false;
            btnText.style.display = 'inline';
            btnLoading.style.display = 'none';
        }
    });

    // Copy to clipboard functionality
    copyBtn.addEventListener('click', () => {
        const text = simplifiedOutput.textContent;
        navigator.clipboard.writeText(text).then(() => {
            const originalText = copyBtn.textContent;
            copyBtn.textContent = '✓ Copied!';
            setTimeout(() => {
                copyBtn.textContent = originalText;
            }, 2000);
        }).catch(err => {
            console.error('Failed to copy:', err);
            alert('Failed to copy to clipboard');
        });
    });

    // Text-to-speech functionality
    speakBtn.addEventListener('click', () => {
        const text = simplifiedOutput.textContent;

        // Cancel any ongoing speech
        window.speechSynthesis.cancel();

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 0.9;
        utterance.pitch = 1;

        // Set language based on selection
        const langMap = {
            'en': 'en-US',
            'es': 'es-ES',
            'zh': 'zh-CN',
            'hi': 'hi-IN',
            'ar': 'ar-SA',
            'fr': 'fr-FR',
            'pt': 'pt-BR',
            'ru': 'ru-RU'
        };
        utterance.lang = langMap[languageSelect.value] || 'en-US';

        utterance.onstart = () => {
            speakBtn.textContent = '⏸ Stop Reading';
        };

        utterance.onend = () => {
            speakBtn.textContent = 'Read Aloud';
        };

        if (window.speechSynthesis.speaking) {
            window.speechSynthesis.cancel();
            speakBtn.textContent = 'Read Aloud';
        } else {
            window.speechSynthesis.speak(utterance);
        }
    });
});
