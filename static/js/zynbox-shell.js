/* ZynBox Unified JWT/Session API Client & Alpine Shell (deferred, non-render-blocking) */
window.ZynAPI = {
    ACCESS_KEY: 'zynbox_access_token',
    REFRESH_KEY: 'zynbox_refresh_token',
    USER_KEY: 'zynbox_user',

    getCsrfToken() {
        const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
        return match ? decodeURIComponent(match[1]) : '';
    },
    getAccessToken() {
        return localStorage.getItem(this.ACCESS_KEY) || '';
    },
    getRefreshToken() {
        return localStorage.getItem(this.REFRESH_KEY) || '';
    },
    getUser() {
        if (window.ZYN_SESSION_USER) {
            return window.ZYN_SESSION_USER;
        }
        try {
            const raw = localStorage.getItem(this.USER_KEY);
            return raw ? JSON.parse(raw) : null;
        } catch {
            return null;
        }
    },
    isLoggedIn() {
        return Boolean(window.ZYN_SESSION_USER || this.getAccessToken());
    },
    setSession({ access, refresh, user }) {
        if (access) localStorage.setItem(this.ACCESS_KEY, access);
        if (refresh) localStorage.setItem(this.REFRESH_KEY, refresh);
        if (user) localStorage.setItem(this.USER_KEY, JSON.stringify(user));
        window.dispatchEvent(new CustomEvent('zynbox-auth-changed', { detail: { user: this.getUser() } }));
    },
    clearSession() {
        localStorage.removeItem(this.ACCESS_KEY);
        localStorage.removeItem(this.REFRESH_KEY);
        localStorage.removeItem(this.USER_KEY);
        window.ZYN_SESSION_USER = null;
        window.dispatchEvent(new CustomEvent('zynbox-auth-changed', { detail: { user: null } }));
    },
    async refreshAccessToken() {
        const refresh = this.getRefreshToken();
        if (!refresh) return false;
        try {
            const res = await fetch('/api/auth/token/refresh/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ refresh }),
            });
            if (!res.ok) {
                localStorage.removeItem(this.ACCESS_KEY);
                localStorage.removeItem(this.REFRESH_KEY);
                localStorage.removeItem(this.USER_KEY);
                return false;
            }
            const data = await res.json();
            localStorage.setItem(this.ACCESS_KEY, data.access);
            if (data.refresh) localStorage.setItem(this.REFRESH_KEY, data.refresh);
            return true;
        } catch {
            return false;
        }
    },
    async request(url, options = {}, retry = true) {
        const headers = Object.assign({ 'Accept': 'application/json' }, options.headers || {});
        if (options.body && !(options.body instanceof FormData) && !headers['Content-Type']) {
            headers['Content-Type'] = 'application/json';
        }
        const token = this.getAccessToken();
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        const method = (options.method || 'GET').toUpperCase();
        if (!['GET', 'HEAD', 'OPTIONS', 'TRACE'].includes(method)) {
            const csrf = this.getCsrfToken();
            if (csrf) headers['X-CSRFToken'] = csrf;
        }
        const response = await fetch(url, Object.assign({ credentials: 'same-origin' }, options, { headers }));
        if (response.status === 401 && retry && this.getRefreshToken()) {
            const refreshed = await this.refreshAccessToken();
            if (refreshed) {
                return this.request(url, options, false);
            }
        }
        return response;
    },
    async getJSON(url) {
        const res = await this.request(url);
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
            throw new Error(data.error || data.detail || `Request failed (${res.status})`);
        }
        return data;
    },
    async postJSON(url, body) {
        const res = await this.request(url, {
            method: 'POST',
            body: JSON.stringify(body),
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
            const details = data.details ? Object.values(data.details).flat().join(' ') : '';
            throw new Error(details || data.error || data.detail || `Request failed (${res.status})`);
        }
        return data;
    },
    _injectedOverlayScripts: new Set(),
    _adResizeListenerBound: false,

    isStandaloneOrMobile() {
        const isStandalone = Boolean(
            (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) ||
            window.navigator.standalone === true
        );
        const isMobileUA = /Android|iPhone|iPad|iPod|Mobile|WebView|wv/i.test(navigator.userAgent || '');
        return isStandalone || isMobileUA;
    },

    triggerDownload(url) {
        if (!url) return;
        if (this.isStandaloneOrMobile()) {
            // Direct top-level navigation onto Content-Disposition: attachment reliably triggers OS download manager in Android/iOS PWAs
            window.location.href = url;
            return;
        }
        const a = document.createElement('a');
        a.href = url;
        a.rel = 'noopener';
        a.style.display = 'none';
        document.body.appendChild(a);
        a.click();
        setTimeout(() => a.remove(), 1000);
    },

    _getDefaultAdSize(slotKey) {
        const key = String(slotKey || '').toLowerCase();
        if (key.includes('mid') || key.includes('interstitial') || key.includes('gate')) {
            return { width: 300, height: 250 };
        }
        return { width: 728, height: 90 };
    },

    _parseAdDimensions(scriptHtml, slotKey) {
        const defaults = this._getDefaultAdSize(slotKey);
        const widthMatch = scriptHtml.match(/['"]?width['"]?\s*:\s*(\d+)/i);
        const heightMatch = scriptHtml.match(/['"]?height['"]?\s*:\s*(\d+)/i);
        const width = widthMatch ? parseInt(widthMatch[1], 10) : defaults.width;
        const height = heightMatch ? parseInt(heightMatch[1], 10) : defaults.height;
        return {
            width: Number.isFinite(width) && width > 0 ? width : defaults.width,
            height: Number.isFinite(height) && height > 0 ? height : defaults.height,
        };
    },

    _splitAdScriptParts(scriptHtml) {
        const parser = new DOMParser();
        const doc = parser.parseFromString(scriptHtml, 'text/html');
        const nodes = [
            ...Array.from(doc.head ? doc.head.childNodes : []),
            ...Array.from(doc.body ? doc.body.childNodes : []),
        ];

        const bannerParts = [];
        const overlayScripts = [];

        for (let i = 0; i < nodes.length; i += 1) {
            const node = nodes[i];
            if (node.nodeType === Node.TEXT_NODE) {
                if (node.textContent && node.textContent.trim()) {
                    bannerParts.push(node.textContent);
                }
                continue;
            }
            if (node.nodeType !== Node.ELEMENT_NODE) continue;

            const tag = node.tagName.toUpperCase();
            if (tag === 'SCRIPT') {
                const text = node.textContent || '';
                const hasAtOptions = /\batOptions\b/.test(text);
                if (hasAtOptions) {
                    bannerParts.push(node.outerHTML);
                    // Pair with the immediately following companion external invoke <script>
                    let j = i + 1;
                    while (j < nodes.length && nodes[j].nodeType === Node.TEXT_NODE && !nodes[j].textContent.trim()) {
                        j += 1;
                    }
                    if (
                        j < nodes.length &&
                        nodes[j].nodeType === Node.ELEMENT_NODE &&
                        nodes[j].tagName.toUpperCase() === 'SCRIPT' &&
                        nodes[j].getAttribute('src')
                    ) {
                        bannerParts.push(nodes[j].outerHTML);
                        i = j;
                    }
                } else {
                    // Floating / overlay script (e.g., Adsterra Social Bar) without atOptions
                    overlayScripts.push(node.outerHTML);
                }
            } else {
                bannerParts.push(node.outerHTML);
            }
        }

        return {
            bannerHtml: bannerParts.join('\n').trim(),
            overlayScripts,
        };
    },

    injectOverlayScriptOnce(scriptHtml) {
        if (!scriptHtml || !document.body) return;
        const key = scriptHtml.trim();
        if (!key || this._injectedOverlayScripts.has(key)) return;
        this._injectedOverlayScripts.add(key);

        const range = document.createRange();
        range.selectNode(document.body);
        const fragment = range.createContextualFragment(key);
        document.body.appendChild(fragment);
    },

    _applyAdBannerScale(scalerEl, containerEl) {
        if (!scalerEl) return;
        const iframe = scalerEl.querySelector('iframe');
        if (!iframe) return;

        const nativeW = parseInt(scalerEl.dataset.adWidth || '728', 10);
        const nativeH = parseInt(scalerEl.dataset.adHeight || '90', 10);
        const parentW = containerEl && containerEl.clientWidth > 0
            ? containerEl.clientWidth
            : Math.max(240, window.innerWidth - 48);
        const maxAvailable = window.innerWidth < 740
            ? Math.min(parentW, Math.max(240, window.innerWidth - 48))
            : parentW;

        const scale = nativeW > maxAvailable ? Math.max(0.3, maxAvailable / nativeW) : 1;
        const scaledW = Math.round(nativeW * scale);
        const scaledH = Math.round(nativeH * scale);

        scalerEl.style.width = `${scaledW}px`;
        scalerEl.style.height = `${scaledH}px`;
        iframe.style.width = `${nativeW}px`;
        iframe.style.height = `${nativeH}px`;
        iframe.style.maxWidth = 'none';
        iframe.style.transformOrigin = 'top left';
        iframe.style.transform = scale < 1 ? `scale(${scale.toFixed(4)})` : 'none';
    },

    rescaleAllAdBanners() {
        document.querySelectorAll('.zyn-ad-scaler').forEach((scalerEl) => {
            this._applyAdBannerScale(scalerEl, scalerEl.parentElement);
        });
    },

    _ensureAdResizeListener() {
        if (this._adResizeListenerBound) return;
        this._adResizeListenerBound = true;
        let resizeTimer = null;
        window.addEventListener(
            'resize',
            () => {
                clearTimeout(resizeTimer);
                resizeTimer = setTimeout(() => this.rescaleAllAdBanners(), 120);
            },
            { passive: true }
        );
    },

    _isAdIframeFilled(iframe) {
        try {
            const doc = iframe && iframe.contentWindow && iframe.contentWindow.document;
            if (!doc || !doc.body) return false;
            const nonScriptNodes = Array.from(doc.body.querySelectorAll('*')).filter((el) => {
                const tag = el.tagName ? el.tagName.toUpperCase() : '';
                return tag !== 'SCRIPT' && tag !== 'STYLE' && tag !== 'NOSCRIPT' && tag !== 'META' && tag !== 'LINK';
            });
            for (const el of nonScriptNodes) {
                const tag = el.tagName.toUpperCase();
                if (tag === 'IFRAME' || tag === 'IMG' || tag === 'OBJECT' || tag === 'EMBED' || tag === 'CANVAS' || tag === 'VIDEO') {
                    const rect = el.getBoundingClientRect();
                    if (rect.height > 12 || rect.width > 12 || el.offsetHeight > 12) {
                        return true;
                    }
                }
                const rect = el.getBoundingClientRect();
                if (rect.height > 20 && rect.width > 40) {
                    return true;
                }
            }
            return false;
        } catch {
            // Cross-origin access error indicates a third-party creative navigated/loaded
            return true;
        }
    },

    _handleBlockedAdSlot(containerEl, slotKey) {
        if (!containerEl) return;
        const wrapper = containerEl.closest('[data-ad-wrapper]');
        const wrapperKind = wrapper ? wrapper.getAttribute('data-ad-wrapper') : '';
        const sponsoredBadge = wrapper ? wrapper.querySelector('[data-ad-label]') : null;
        if (sponsoredBadge) {
            sponsoredBadge.style.display = 'none';
        }

        const key = String(slotKey || wrapperKind || '').toLowerCase();
        // Top header slot collapses cleanly when adblocked so above-the-fold stays crisp
        if (wrapper && (wrapperKind === 'top' || key.includes('top'))) {
            containerEl.innerHTML = '';
            wrapper.style.display = 'none';
            const mainEl = document.querySelector('main');
            if (mainEl) {
                mainEl.classList.remove('pt-2');
                mainEl.classList.add('pt-20');
            }
            return;
        }

        // Mid, bottom, and interstitial slots display a sleek compact ZynBox Android App house promo
        containerEl.innerHTML =
            '<div class="w-full max-w-2xl mx-auto px-4 py-3 rounded-xl bg-gradient-to-r from-fuchsia-600/20 via-violet-600/20 to-cyan-500/20 border border-white/15 flex flex-col sm:flex-row items-center justify-between gap-3 text-left">' +
            '  <div class="flex items-center gap-3 min-w-0">' +
            '    <span class="w-9 h-9 rounded-xl zyn-gradient text-white font-black text-sm flex items-center justify-center shrink-0 shadow">Z</span>' +
            '    <div class="min-w-0">' +
            '      <p class="text-xs sm:text-sm font-extrabold text-white truncate">Get the ZynBox Android App</p>' +
            '      <p class="text-[11px] text-zinc-300 truncate">1-Tap HD Video Downloads, WhatsApp Status Saver &amp; Speed Test.</p>' +
            '    </div>' +
            '  </div>' +
            '  <a href="/speed-test/" class="shrink-0 px-3.5 py-1.5 rounded-lg zyn-gradient text-white text-xs font-bold shadow hover:opacity-95 transition">Explore ZynBox &rarr;</a>' +
            '</div>';
    },

    _watchAdIframeFill(iframe, containerEl, slotKey, sig) {
        let settled = false;
        const evaluate = () => {
            if (settled) return;
            if (!containerEl.isConnected || containerEl.dataset.zynAdSig !== sig) return;
            if (this._isAdIframeFilled(iframe)) {
                settled = true;
                return;
            }
            settled = true;
            this._handleBlockedAdSlot(containerEl, slotKey);
        };

        try {
            const doc = iframe.contentWindow && iframe.contentWindow.document;
            if (doc) {
                doc.querySelectorAll('script[src]').forEach((scriptEl) => {
                    scriptEl.addEventListener('error', () => {
                        setTimeout(evaluate, 1200);
                    }, { once: true });
                });
            }
        } catch {}

        setTimeout(evaluate, 3000);
    },

    injectAdScript(containerEl, scriptHtml, slotKey = '') {
        if (!scriptHtml) return;
        const { bannerHtml, overlayScripts } = this._splitAdScriptParts(scriptHtml);

        // 1. Floating / overlay scripts (e.g., Adsterra Social Bar) execute once directly in document.body
        for (const overlayScript of overlayScripts) {
            this.injectOverlayScriptOnce(overlayScript);
        }

        if (!containerEl) return;

        // 2. Banner / Interstitial atOptions & HTML slots execute inside isolated, same-origin iframes
        if (!bannerHtml) {
            containerEl.innerHTML = '';
            delete containerEl.dataset.zynAdSig;
            return;
        }

        const sig = `${slotKey}::${bannerHtml}`;
        if (containerEl.dataset.zynAdSig === sig && containerEl.querySelector('iframe')) {
            this.rescaleAllAdBanners();
            return;
        }

        const { width, height } = this._parseAdDimensions(bannerHtml, slotKey);
        const html =
            '<!DOCTYPE html><html><head><meta charset="utf-8">' +
            '<style>html,body{margin:0;padding:0;background:transparent;display:flex;justify-content:center;align-items:center;overflow:hidden;width:100%;height:100%;}</style>' +
            '</head><body>' +
            bannerHtml +
            '</body></html>';

        const scaler = document.createElement('div');
        scaler.className = 'zyn-ad-scaler';
        scaler.dataset.adWidth = String(width);
        scaler.dataset.adHeight = String(height);
        scaler.style.position = 'relative';
        scaler.style.margin = '0 auto';
        scaler.style.overflow = 'hidden';

        const iframe = document.createElement('iframe');
        iframe.title = 'Sponsored Advertisement';
        iframe.width = String(width);
        iframe.height = String(height);
        iframe.frameBorder = '0';
        iframe.scrolling = 'no';
        iframe.setAttribute('allowtransparency', 'true');
        iframe.style.border = '0';
        iframe.style.background = 'transparent';
        iframe.style.display = 'block';
        iframe.style.overflow = 'hidden';

        scaler.appendChild(iframe);
        containerEl.innerHTML = '';
        containerEl.appendChild(scaler);
        this._applyAdBannerScale(scaler, containerEl);
        this._ensureAdResizeListener();

        const doc = iframe.contentWindow.document;
        doc.open();
        doc.write(html);
        doc.close();
        containerEl.dataset.zynAdSig = sig;
        this._watchAdIframeFill(iframe, containerEl, slotKey, sig);
    },
};

window.zynToast = function (message, type = 'success') {
    window.dispatchEvent(new CustomEvent('zynbox-toast', { detail: { message, type } }));
};

window.zynOpenAuthModal = function (mode = 'login') {
    window.dispatchEvent(new CustomEvent('zynbox-open-auth', { detail: { mode } }));
};

if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(() => {});
    });
}

function zynShell() {
    return {
        scrolled: false,
        mobileMenuOpen: false,
        profileOpen: false,
        user: window.ZynAPI.getUser(),

        authModalOpen: false,
        authMode: 'login',
        authSubmitting: false,
        authError: '',
        authForm: { email: '', username: '', password: '', password_confirm: '' },

        topBanner: null,
        bottomBanner: null,

        toast: { visible: false, message: '', type: 'success', timer: null },

        init() {
            window.addEventListener('scroll', () => {
                this.scrolled = window.scrollY > 20;
            }, { passive: true });
            window.addEventListener('zynbox-auth-changed', (e) => {
                this.user = e.detail.user;
                this.loadBannerAds();
            });
            window.addEventListener('zynbox-open-auth', (e) => {
                this.openAuthModal(e.detail?.mode || 'login');
            });
            window.addEventListener('zynbox-toast', (e) => {
                this.showToast(e.detail.message, e.detail.type);
            });

            this.syncProfileIfLoggedIn();
            this.loadBannerAds();
        },

        showToast(message, type = 'success') {
            clearTimeout(this.toast.timer);
            this.toast.message = message;
            this.toast.type = type;
            this.toast.visible = true;
            this.toast.timer = setTimeout(() => { this.toast.visible = false; }, 3500);
        },

        openAuthModal(mode = 'login') {
            this.authMode = mode;
            this.authError = '';
            this.authModalOpen = true;
        },

        async syncProfileIfLoggedIn() {
            if (!window.ZynAPI.isLoggedIn()) return;
            try {
                const profile = await window.ZynAPI.getJSON('/api/auth/me/');
                if (!window.ZYN_SESSION_USER) {
                    localStorage.setItem(window.ZynAPI.USER_KEY, JSON.stringify(profile));
                }
                this.user = profile;
            } catch {}
        },

        async submitAuth() {
            this.authError = '';
            this.authSubmitting = true;
            try {
                const endpoint = this.authMode === 'login' ? '/api/auth/login/' : '/api/auth/register/';
                const payload = this.authMode === 'login'
                    ? { email: this.authForm.email, password: this.authForm.password }
                    : {
                        email: this.authForm.email,
                        username: this.authForm.username,
                        password: this.authForm.password,
                        password_confirm: this.authForm.password_confirm,
                    };
                const data = await window.ZynAPI.postJSON(endpoint, payload);
                window.ZynAPI.setSession({
                    access: data.access,
                    refresh: data.refresh,
                    user: data.user,
                });
                this.authModalOpen = false;
                this.authForm = { email: '', username: '', password: '', password_confirm: '' };
                window.zynToast(`Welcome, ${data.user.username}!`);
            } catch (err) {
                this.authError = err.message || 'Authentication failed.';
            } finally {
                this.authSubmitting = false;
            }
        },

        async logout() {
            const hadSession = Boolean(window.ZYN_SESSION_USER);
            const refresh = window.ZynAPI.getRefreshToken();
            try {
                if (refresh) {
                    await window.ZynAPI.request('/api/auth/logout/', {
                        method: 'POST',
                        body: JSON.stringify({ refresh }),
                    });
                }
            } catch {}
            window.ZynAPI.clearSession();
            this.profileOpen = false;
            if (hadSession) {
                window.location.href = '/accounts/logout/';
                return;
            }
            window.zynToast('Signed out successfully.');
        },

        async loadBannerAds() {
            try {
                const data = await window.ZynAPI.getJSON('/api/ads/?placement=banner&platform=web');
                const ads = data.ads || [];
                this.topBanner = ads.find(a => a.slot_key === 'web_top_banner' || a.slot_key.includes('top')) || ads[0] || null;
                this.bottomBanner = ads.find(a => a.slot_key === 'web_bottom_banner' || a.slot_key.includes('bottom')) || null;

                this.$nextTick(() => {
                    if (this.topBanner) {
                        if (this.topBanner.script_code && this.$refs.topBannerScript) {
                            window.ZynAPI.injectAdScript(
                                this.$refs.topBannerScript,
                                this.topBanner.script_code,
                                this.topBanner.slot_key || 'web_top_banner'
                            );
                        }
                        this.trackAdEvent(this.topBanner.id, 'impression');
                    }
                    if (this.bottomBanner) {
                        if (this.bottomBanner.script_code && this.$refs.bottomBannerScript) {
                            window.ZynAPI.injectAdScript(
                                this.$refs.bottomBannerScript,
                                this.bottomBanner.script_code,
                                this.bottomBanner.slot_key || 'web_bottom_banner'
                            );
                        }
                        this.trackAdEvent(this.bottomBanner.id, 'impression');
                    }
                });
            } catch {
                this.topBanner = null;
                this.bottomBanner = null;
            }
        },

        trackAdEvent(adId, eventType) {
            if (!adId) return;
            fetch(`/api/ads/${adId}/track/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ event_type: eventType }),
            }).catch(() => {});
        },
    };
}
