import { typesetMath } from './MathJax'

let prism
function loadPrism() {
    if (!prism) {
        prism = new Promise((resolve, reject) => {
            const script = document.createElement('script')
            script.src = 'https://lpxz.oss-cn-zhangjiakou.aliyuncs.com/jsDelivr/prism/tomorrow-night/prism.min.js'
            script.dataset.manual = ''
            script.onload = () => resolve(window.Prism)
            script.onerror = reject
            document.head.append(script)
        }).catch(() => {
            prism = null
        })
    }
    return prism
}

export function enhanceArticle(element) {
    if (element.querySelector('pre code[class*="language-"]')) {
        loadPrism().then(highlighter => {
            if (element.isConnected) highlighter?.highlightAllUnder(element)
        })
    }
    if (element.querySelector('.arithmatex')) {
        typesetMath(element)
    }
}
