window.addEventListener('DOMContentLoaded', event => {
    // Initialize i18next
    i18next
        .use(i18nextBrowserLanguageDetector)
        .use(i18nextHttpBackend)
        .init({
            lng: 'en', // Default language
            fallbackLng: 'en',
            backend: {
                loadPath: '/static/northwindapp/translations/{{lng}}.json?v=1.0'
            },
            detection: {
                order: ['querystring', 'cookie', 'localStorage'],
                caches: ['cookie', 'localStorage']
            }
        }, function(err, t) {
            if (err) {
                console.error('Error initializing i18next:', err);
                return;
            }
            // Set the language to the saved language or default
            const savedLanguage = localStorage.getItem('language') || 'en';
            console.log('Saved language:', savedLanguage);
            i18next.changeLanguage(savedLanguage, (err) => {
                if (err) {
                    console.error('Error changing language:', err);
                    return;
                }
                updateContent();
                // Set the language selector to the saved language
                const languageSelector = document.getElementById('language');
                if (languageSelector) {
                    languageSelector.value = savedLanguage;
                }
            });
        });

    function updateContent() {
        document.querySelectorAll('[data-i18n]').forEach(function(element) {
            const key = element.getAttribute('data-i18n');
            const translatedText = i18next.t(key);
            if (translatedText) {
                if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
                    element.setAttribute('placeholder', translatedText);
                } else {
                    element.textContent = translatedText;
                }
            } else {
                console.warn(`Missing translation for key: ${key}`);
            }
        });
    }

    // Define changeLanguage in a way that it is accessible globally
    window.changeLanguage = function(language) {
        i18next.changeLanguage(language, (err) => {
            if (err) {
                console.error('Error changing language:', err);
                return;
            }
            updateContent();
            localStorage.setItem('language', language);
            console.log('Language changed to:', language);
        });
    }

    // Add event listener for language change
    const languageSelector = document.getElementById('language');
    if (languageSelector) {
        languageSelector.addEventListener('change', (event) => {
            const selectedLanguage = event.target.value;
            console.log('Language selector changed to:', selectedLanguage);
            changeLanguage(selectedLanguage);
        });
    }
});
