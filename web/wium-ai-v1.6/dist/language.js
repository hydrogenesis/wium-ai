'use strict';
document.documentElement.classList.add('js');
if (['zh','zh-CN'].includes(new URLSearchParams(location.search).get('lang'))) document.documentElement.lang='zh-CN';
