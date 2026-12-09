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
    _adSlotQueue: [],
    _adQueueRunning: false,
    _mobileBannerFallbackHtml: '',
    _DEFAULT_MOBILE_BANNER_HTML:
        "<script>\n" +
        "  atOptions = {\n" +
        "    'key' : 'daa1a250f7642349825a434c3f995813',\n" +
        "    'format' : 'iframe',\n" +
        "    'height' : 250,\n" +
        "    'width' : 300,\n" +
        "    'params' : {}\n" +
        "  };\n" +
        "</script>\n" +
        '<script data-cfasync="false" src="https://bicea.org/22/daa1a250f7642349825a434c3f995813"></script>',

    registerMobileBannerCandidate(adsList) {
        if (!Array.isArray(adsList)) return;
        const midOrCompact = adsList.find((ad) => {
            if (!ad || !ad.script_code) return false;
            const { bannerHtml } = this._splitAdScriptParts(ad.script_code);
            if (!bannerHtml) return false;
            const dims = this._parseAdDimensions(bannerHtml, ad.slot_key || '');
            return dims.width <= 320 && dims.height >= 200;
        });
        if (midOrCompact) {
            const { bannerHtml } = this._splitAdScriptParts(midOrCompact.script_code);
            if (bannerHtml) {
                this._mobileBannerFallbackHtml = bannerHtml;
            }
        }
    },

    getMobileBannerHtml() {
        return this._mobileBannerFallbackHtml || this._DEFAULT_MOBILE_BANNER_HTML;
    },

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

        const parser = new DOMParser();
        const parsed = parser.parseFromString(key, 'text/html');
        const nodes = [
            ...Array.from(parsed.head ? parsed.head.childNodes : []),
            ...Array.from(parsed.body ? parsed.body.childNodes : []),
        ];

        for (const node of nodes) {
            if (node.nodeType === Node.ELEMENT_NODE && node.tagName.toUpperCase() === 'SCRIPT') {
                const s = document.createElement('script');
                s.type = node.getAttribute('type') || 'text/javascript';
                for (const attr of Array.from(node.attributes)) {
                    if (attr.name !== 'type' && attr.name !== 'src') {
                        s.setAttribute(attr.name, attr.value);
                    }
                }
                const src = node.getAttribute('src');
                if (src) {
                    s.async = true;
                    s.src = src;
                } else {
                    s.text = node.textContent || '';
                }
                document.body.appendChild(s);
            }
        }
    },

    _enqueueAdSlot(taskFn) {
        this._adSlotQueue.push(taskFn);
        if (!this._adQueueRunning) {
            this._drainAdSlotQueue();
        }
    },

    _drainAdSlotQueue() {
        if (this._adSlotQueue.length === 0) {
            this._adQueueRunning = false;
            return;
        }
        this._adQueueRunning = true;
        const nextTask = this._adSlotQueue.shift();
        let finished = false;
        const finish = () => {
            if (finished) return;
            finished = true;
            setTimeout(() => this._drainAdSlotQueue(), 60);
        };
        try {
            nextTask(finish);
        } catch {
            finish();
        }
    },

    injectAdScript(containerEl, scriptHtml, slotKey = '') {
        if (!scriptHtml) return;
        const { bannerHtml: rawBannerHtml, overlayScripts } = this._splitAdScriptParts(scriptHtml);

        // 1. Floating / overlay scripts (e.g., Adsterra Social Bar) execute once directly in document.body on mobile & desktop
        for (const overlayScript of overlayScripts) {
            this.injectOverlayScriptOnce(overlayScript);
        }

        if (!containerEl) return;

        // 2. Banner / Interstitial atOptions & HTML slots execute directly in page DOM (real origin & referrer)
        if (!rawBannerHtml) {
            containerEl.innerHTML = '';
            delete containerEl.dataset.zynAdSig;
            return;
        }

        let effectiveBannerHtml = rawBannerHtml;
        let { width, height } = this._parseAdDimensions(effectiveBannerHtml, slotKey);

        // On mobile viewports (< 768px), swap wide 728x90 banners to the mobile-native 300x250 Adsterra unit
        const isMobileViewport = (window.innerWidth || 0) < 768;
        if (isMobileViewport && width > 360) {
            effectiveBannerHtml = this.getMobileBannerHtml();
            width = 300;
            height = 250;
        }

        const sig = `${slotKey}::${isMobileViewport ? 'm' : 'd'}::${effectiveBannerHtml}`;
        if (containerEl.dataset.zynAdSig === sig && containerEl.querySelector('.zyn-ad-stage')) {
            return;
        }

        const scaler = document.createElement('div');
        scaler.className = 'zyn-ad-scaler';
        scaler.dataset.adWidth = String(width);
        scaler.dataset.adHeight = String(height);
        scaler.style.position = 'relative';
        scaler.style.width = '100%';
        scaler.style.minHeight = `${height}px`;
        scaler.style.margin = '0 auto';
        scaler.style.display = 'flex';
        scaler.style.justifyContent = 'center';
        scaler.style.alignItems = 'center';
        scaler.style.overflow = 'visible';

        const stage = document.createElement('div');
        stage.className = 'zyn-ad-stage';
        stage.style.width = `${width}px`;
        stage.style.minWidth = `${width}px`;
        stage.style.minHeight = `${height}px`;
        stage.style.margin = '0 auto';
        stage.style.display = 'flex';
        stage.style.justifyContent = 'center';
        stage.style.alignItems = 'center';
        stage.style.background = 'transparent';
        stage.style.overflow = 'visible';

        scaler.appendChild(stage);
        containerEl.innerHTML = '';
        containerEl.appendChild(scaler);
        containerEl.dataset.zynAdSig = sig;

        // Queue sequential execution so each slot sets window.atOptions right before its invoke.js loads
        this._enqueueAdSlot((done) => {
            if (!stage.isConnected || containerEl.dataset.zynAdSig !== sig) {
                done();
                return;
            }

            const parser = new DOMParser();
            const parsed = parser.parseFromString(effectiveBannerHtml, 'text/html');
            const parsedNodes = [
                ...Array.from(parsed.head ? parsed.head.childNodes : []),
                ...Array.from(parsed.body ? parsed.body.childNodes : []),
            ];

            const inlineScripts = [];
            const externalScripts = [];

            for (const node of parsedNodes) {
                if (node.nodeType === Node.ELEMENT_NODE && node.tagName.toUpperCase() === 'SCRIPT') {
                    const src = node.getAttribute('src');
                    if (src) {
                        externalScripts.push(node);
                    } else if ((node.textContent || '').trim()) {
                        inlineScripts.push(node);
                    }
                } else if (
                    node.nodeType === Node.ELEMENT_NODE ||
                    (node.nodeType === Node.TEXT_NODE && (node.textContent || '').trim())
                ) {
                    stage.appendChild(document.importNode(node, true));
                }
            }

            // Execute inline atOptions config immediately in the main window
            for (const inlineNode of inlineScripts) {
                const s1 = document.createElement('script');
                s1.type = inlineNode.getAttribute('type') || 'text/javascript';
                s1.text = inlineNode.textContent || '';
                stage.appendChild(s1);
            }

            if (externalScripts.length === 0) {
                done();
                return;
            }

            let idx = 0;
            const loadNextExternal = () => {
                if (idx >= externalScripts.length || !stage.isConnected) {
                    done();
                    return;
                }
                const extNode = externalScripts[idx++];
                const s2 = document.createElement('script');
                s2.type = extNode.getAttribute('type') || 'text/javascript';
                s2.async = false;
                for (const attr of Array.from(extNode.attributes)) {
                    if (attr.name !== 'src' && attr.name !== 'type' && attr.name !== 'async') {
                        s2.setAttribute(attr.name, attr.value);
                    }
                }
                let settled = false;
                const safetyTimer = setTimeout(() => {
                    if (settled) return;
                    settled = true;
                    loadNextExternal();
                }, 4000);
                s2.onload = () => {
                    if (settled) return;
                    settled = true;
                    clearTimeout(safetyTimer);
                    loadNextExternal();
                };
                s2.onerror = () => {
                    if (settled) return;
                    settled = true;
                    clearTimeout(safetyTimer);
                    loadNextExternal();
                };
                s2.src = extNode.getAttribute('src');
                stage.appendChild(s2);
            };

            loadNextExternal();
        });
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
                window.ZynAPI.registerMobileBannerCandidate(ads);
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
