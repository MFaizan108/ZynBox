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
    injectAdScript(containerEl, scriptHtml) {
        if (!containerEl || !scriptHtml) return;
        containerEl.innerHTML = '';
        const range = document.createRange();
        range.selectNode(containerEl);
        const fragment = range.createContextualFragment(scriptHtml);
        containerEl.appendChild(fragment);
    },
};

window.zynToast = function (message, type = 'success') {
    window.dispatchEvent(new CustomEvent('zynbox-toast', { detail: { message, type } }));
};

window.zynOpenAuthModal = function (mode = 'login') {
    window.dispatchEvent(new CustomEvent('zynbox-open-auth', { detail: { mode } }));
};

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
                        if (this.topBanner.script_code) {
                            window.ZynAPI.injectAdScript(this.$refs.topBannerScript, this.topBanner.script_code);
                        }
                        this.trackAdEvent(this.topBanner.id, 'impression');
                    }
                    if (this.bottomBanner) {
                        if (this.bottomBanner.script_code) {
                            window.ZynAPI.injectAdScript(this.$refs.bottomBannerScript, this.bottomBanner.script_code);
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
