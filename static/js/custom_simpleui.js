// Custom JavaScript to override SimpleUI behavior
(function() {
    // Override the language function to return English for home page
    function overrideLanguageFunction() {
        if (window.getLanuage) {
            window.originalGetLanuage = window.getLanuage;
            window.getLanuage = function(key) {
                if (key === 'Home page' || key === '首页') {
                    return 'Home';
                }
                if (window.originalGetLanuage) {
                    return window.originalGetLanuage(key);
                }
                return key;
            };
        }
    }
    
    // Override the Lanuages object
    function overrideLanguagesObject() {
        if (window.Lanuages) {
            window.Lanuages['Home page'] = 'Home';
            window.Lanuages['首页'] = 'Home';
        }
    }
    
    // Replace all occurrences of '首页' with 'Home'
    function replaceHomeText() {
        // Use more specific selectors
        var elements = document.querySelectorAll('span, a, div');
        elements.forEach(function(element) {
            if (element.textContent && element.textContent.trim() === '首页') {
                element.textContent = 'Home';
            }
            // Also check for innerHTML
            if (element.innerHTML && element.innerHTML.includes('首页')) {
                element.innerHTML = element.innerHTML.replace(/首页/g, 'Home');
            }
        });
    }
    
    // Use MutationObserver to watch for DOM changes
    function setupMutationObserver() {
        var observer = new MutationObserver(function(mutations) {
            mutations.forEach(function(mutation) {
                if (mutation.addedNodes.length > 0) {
                    replaceHomeText();
                }
            });
        });
        
        // Observe the entire document
        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }
    
    // Execute functions immediately
    overrideLanguageFunction();
    overrideLanguagesObject();
    
    // Wait for DOM to be ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function() {
            replaceHomeText();
            setupMutationObserver();
        });
    } else {
        replaceHomeText();
        setupMutationObserver();
    }
    
    // Also run after a short delay to ensure SimpleUI has loaded
    setTimeout(function() {
        overrideLanguageFunction();
        overrideLanguagesObject();
        replaceHomeText();
    }, 1000);
    
    // Run again after 2 seconds to be safe
    setTimeout(function() {
        overrideLanguageFunction();
        overrideLanguagesObject();
        replaceHomeText();
    }, 2000);
})();