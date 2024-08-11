// Shared translation script

const originalTexts = {
    nav: [],
    headers: [],
    cookieBanner: [],
    privacyPolicy: [],
    testimonials: [],
    services: [],
    reports: [],
    reportButtons: [],
    projects: [],
    projectTitleBar: [],
    teams: [],
    clients: [],
    contact: []

};

document.addEventListener('DOMContentLoaded', function() {
    function storeOriginalTexts(selector, category) {
        document.querySelectorAll(selector).forEach(item => {
            originalTexts[category].push({ element: item, text: item.textContent });
        });
    }

    // Store original texts for index.html
    storeOriginalTexts('.nav-link', 'nav');
    storeOriginalTexts('#title, #paragraph1, #paragraph2, #button', 'headers');
    storeOriginalTexts('#cookie-consent-banner h2, #cookie-consent-banner p, #cookie-consent-banner label, #cookie-consent-banner button, #cookie-consent-banner a', 'cookieBanner');
    storeOriginalTexts('#privacy-policy-banner h2, #privacy-policy-banner p, #privacy-policy-banner a', 'privacyPolicy');
    storeOriginalTexts('.testimonial-text', 'testimonials');
    storeOriginalTexts('#testimonials .title-bar p, #testimonials .title-bar h2', 'testimonials');
    storeOriginalTexts('#services .service-block h3, #services .service-block p, #services .service-block .sub-divider', 'services');
    storeOriginalTexts('#services .title-bar p, #services .title-bar h2', 'services');
    storeOriginalTexts('#reports .title-bar p, #reports .title-bar h2', 'reports');
    storeOriginalTexts('#reports .report-card h3, #reports .report-card p', 'reports');
    storeOriginalTexts('#reports .report-card a', 'reportButtons');
    storeOriginalTexts('#projects .title-bar p, #projects .title-bar h2', 'projectTitleBar');
    storeOriginalTexts('#projects .project-card .project-front h3', 'projects');
    storeOriginalTexts('#projects .project-back li', 'projects');
    storeOriginalTexts('#team .title-bar p, #team .title-bar h2', 'teams');
    storeOriginalTexts('#team .flip-card-front h4, #team .flip-card-front p, #team .flip-card-back h5, #team .flip-card-back p', 'teams');
    storeOriginalTexts('#clients .title-bar p, #clients .title-bar h2', 'clients');
    storeOriginalTexts('#contact .title-bar p, #contact .title-bar h2', 'contact');
    storeOriginalTexts('#contact .text-center p', 'contact');
    storeOriginalTexts('#contact label', 'contact');
    storeOriginalTexts('#contact .send', 'contact');
    storeOriginalTexts('#contact .contact-link', 'contact');
    storeOriginalTexts('#contact #subscribeText', 'contact');

     // Ensure event listeners are attached correctly
     document.getElementById('cookie-consent-banner').addEventListener('click', function(event) {
        if (event.target.matches('a[href="#"]')) {
            showPrivacyPolicyBanner();
        }
    });

    document.getElementById('privacy-policy-banner').addEventListener('click', function(event) {
        if (event.target.matches('#close-privacy-policy')) {
            hidePrivacyPolicyBanner();
        }
    });

    document.getElementById('close-banner').addEventListener('click', hideCookieConsentBanner);
    document.querySelector('.button-container button').addEventListener('click', saveCookiePreferences);
});

function translateContent() {
    const destLang = document.getElementById('language-select').value;

    if (destLang === 'en') {
        for (const category in originalTexts) {
            originalTexts[category].forEach(item => {
                item.element.textContent = item.text;
            });
        }
        return;
    }

    function translateTextElements(selector, category) {
        document.querySelectorAll(selector).forEach(item => {
            const text = item.textContent;
            fetch('/translate/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text, dest_lang: destLang }),
            })
            .then(response => response.json())
            .then(data => {
                item.textContent = data.translated_text;
            })
            .catch(error => {
                console.error('Error:', error);
            });
        });
    }

    translateTextElements('.nav-link', 'nav');
    translateTextElements('#title, #paragraph1, #paragraph2, #button', 'headers');
    translateTextElements('#cookie-consent-banner h2, #cookie-consent-banner p, #cookie-consent-banner label, #cookie-consent-banner button, #cookie-consent-banner a', 'cookieBanner');
    translateTextElements('#privacy-policy-banner h2, #privacy-policy-banner p, #privacy-policy-banner a', 'privacyPolicy');
    translateTextElements('.testimonial-text', 'testimonials');
    translateTextElements('#testimonials .title-bar p, #testimonials .title-bar h2', 'testimonials');
    translateTextElements('#services .service-block h3, #services .service-block p, #services .service-block .sub-divider', 'services');
    translateTextElements('#services .title-bar p, #services .title-bar h2', 'services');
    translateTextElements('#reports .title-bar p, #reports .title-bar h2', 'reports');
    translateTextElements('#reports .report-card h3, #reports .report-card p', 'reports');
    translateTextElements('#reports .report-card a', 'reportButtons');
    translateTextElements('#projects .title-bar p, #projects .title-bar h2', 'projectTitleBar');
    translateTextElements('#projects .project-card .project-front h3', 'projects');
    translateTextElements('#projects .project-back li', 'projects');
    translateTextElements('#team .title-bar p, #team .title-bar h2', 'teams');
    translateTextElements('#team .flip-card-front h4, #team .flip-card-front p, #team .flip-card-back h5, #team .flip-card-back p', 'teams');
    translateTextElements('#clients .title-bar p, #clients .title-bar h2', 'clients');
    translateTextElements('#contact .title-bar p, #contact .title-bar h2', 'contact');
    translateTextElements('#contact .text-center p', 'contact');
    translateTextElements('#contact label', 'contact');
    translateTextElements('#contact .send', 'contact');
    translateTextElements('#contact .contact-link', 'contact');
    translateTextElements('#contact #subscribeText', 'contact');
    
}

