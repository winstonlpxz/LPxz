let mathJax

function loadMathJax() {
    if (!mathJax) {
        window.MathJax = {
            skipStartupTypeset: true,
            showProcessingMessages: false,
            messageStyle: 'none',
            showMathMenu: false,
            tex2jax: {
                inlineMath: [['\\(', '\\)']],
                displayMath: [['\\[', '\\]']],
                ignoreClass: '.*',
                processClass: 'arithmatex'
            },
            TeX: {
                equationNumbers: { autoNumber: 'AMS', useLabelIds: true },
                extensions: ['AMSmath.js', 'AMSsymbols.js', 'extpfeil.js', 'mhchem.js']
            },
            Safe: {
                allow: { URLs: 'none', classes: 'none', cssIDs: 'none', styles: 'none', require: 'none' }
            }
        }
        mathJax = new Promise((resolve, reject) => {
            const script = document.createElement('script')
            script.src = 'https://cdnjs.cloudflare.com/ajax/libs/mathjax/2.7.9/MathJax.js?config=TeX-AMS_CHTML,Safe'
            script.onload = () => resolve(window.MathJax.Hub)
            script.onerror = reject
            document.head.append(script)
        }).catch(() => {
            mathJax = null
        })
    }
    return mathJax
}

export async function typesetMath(element) {
    const hub = await loadMathJax()
    if (element.isConnected && hub) hub.Queue(['Typeset', hub, element])
}
