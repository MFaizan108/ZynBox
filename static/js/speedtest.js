/* ZynBox Ookla-Style Internet Speed Test Engine (Zero VPS Load — Direct Cloudflare Global Edge) */
(function () {
    const CF_DOWN = 'https://speed.cloudflare.com/__down';
    const CF_UP = 'https://speed.cloudflare.com/__up';
    const CF_META = 'https://speed.cloudflare.com/meta';

    // Non-linear Ookla-style scale stops (Mbps) mapped evenly across the 180° semicircle (-90° to +90°)
    const SCALE_STOPS = [0, 1, 5, 10, 25, 50, 100, 250, 500, 1000];
    const ARC_LENGTH = 376.99; // pi * 120 (semicircle radius = 120)

    function mbpsToRatio(mbps) {
        if (!Number.isFinite(mbps) || mbps <= 0) return 0;
        const maxStop = SCALE_STOPS[SCALE_STOPS.length - 1];
        if (mbps >= maxStop) return 1;
        const segments = SCALE_STOPS.length - 1;
        for (let i = 0; i < segments; i += 1) {
            const low = SCALE_STOPS[i];
            const high = SCALE_STOPS[i + 1];
            if (mbps >= low && mbps <= high) {
                const segFrac = (mbps - low) / (high - low);
                return (i + segFrac) / segments;
            }
        }
        return 0;
    }

    function makeRandomBytes(sizeBytes) {
        const buf = new Uint8Array(sizeBytes);
        const step = 65536;
        if (window.crypto && typeof window.crypto.getRandomValues === 'function') {
            for (let offset = 0; offset < sizeBytes; offset += step) {
                const len = Math.min(step, sizeBytes - offset);
                window.crypto.getRandomValues(buf.subarray(offset, offset + len));
            }
        } else {
            for (let i = 0; i < sizeBytes; i += 1) {
                buf[i] = (i * 31) & 255;
            }
        }
        return buf;
    }

    function classifySpeed(downloadMbps, pingMs) {
        if (downloadMbps >= 200) {
            return {
                label: 'Ultra-Fast Fiber / 5G',
                detail: 'Handles 4K HDR streaming, cloud backups, and low-latency competitive gaming effortlessly.',
                badgeClass: 'bg-emerald-500/20 border-emerald-500/40 text-emerald-300',
            };
        }
        if (downloadMbps >= 50) {
            return {
                label: 'Fast Broadband',
                detail: 'Smooth 4K streaming, HD video calls, and multi-device downloads across your home.',
                badgeClass: 'bg-cyan-500/20 border-cyan-500/40 text-cyan-300',
            };
        }
        if (downloadMbps >= 15) {
            return {
                label: 'Good Connection',
                detail: 'Reliable for 1080p Full HD video, social media, and remote work meetings.',
                badgeClass: 'bg-violet-500/20 border-violet-500/40 text-violet-300',
            };
        }
        return {
            label: pingMs && pingMs > 120 ? 'High Latency / Limited' : 'Basic Connection',
            detail: 'Suitable for web browsing, messaging, and standard-definition streaming.',
            badgeClass: 'bg-amber-500/20 border-amber-500/40 text-amber-300',
        };
    }

    window.zynSpeedTest = function zynSpeedTest() {
        return {
            stage: 'idle', // idle | ping | download | upload | complete | error
            running: false,
            errorMsg: '',

            // Live animated gauge state
            displayMbps: 0,
            targetMbps: 0,
            _rafId: null,
            _abortControllers: [],
            _activeXhrs: [],
            _runToken: 0,

            // Measured metrics
            pingMs: null,
            jitterMs: null,
            downloadMbps: null,
            uploadMbps: null,

            // Progress 0..100 across the 3 phases
            stageProgress: 0,

            // Client network metadata
            clientIp: 'Detecting...',
            clientIsp: 'Detecting ISP...',
            serverLocation: 'Cloudflare Global Edge',
            metaLoaded: false,

            init() {
                this.detectClientMeta();
            },

            get gaugeRatio() {
                return mbpsToRatio(this.displayMbps);
            },

            get needleAngle() {
                // -90deg (far left = 0 Mbps) to +90deg (far right = 1000 Mbps)
                return -90 + this.gaugeRatio * 180;
            },

            get arcDashOffset() {
                return (ARC_LENGTH * (1 - this.gaugeRatio)).toFixed(2);
            },

            get stageLabel() {
                if (this.stage === 'ping') return 'Measuring Ping & Jitter...';
                if (this.stage === 'download') return 'Testing Download Speed...';
                if (this.stage === 'upload') return 'Testing Upload Speed...';
                if (this.stage === 'complete') return 'Speed Test Complete';
                if (this.stage === 'error') return 'Connection Issue';
                return 'Ready to Test Your Speed';
            },

            get activeMetricUnit() {
                if (this.stage === 'ping') return 'ms';
                return 'Mbps';
            },

            get formattedGaugeValue() {
                if (this.stage === 'ping' && this.pingMs !== null) {
                    return Math.round(this.pingMs).toString();
                }
                const val = this.displayMbps;
                if (val >= 100) return val.toFixed(1);
                if (val >= 10) return val.toFixed(1);
                return val.toFixed(2);
            },

            get qualitySummary() {
                if (this.stage !== 'complete' || this.downloadMbps === null) return null;
                return classifySpeed(this.downloadMbps, this.pingMs);
            },

            formatMetric(val, decimals = 1) {
                if (val === null || val === undefined || !Number.isFinite(val)) return '--';
                return Number(val).toFixed(decimals);
            },

            _startGaugeAnimation() {
                if (this._rafId) cancelAnimationFrame(this._rafId);
                const tick = () => {
                    const diff = this.targetMbps - this.displayMbps;
                    if (Math.abs(diff) < 0.05) {
                        this.displayMbps = this.targetMbps;
                    } else {
                        this.displayMbps += diff * 0.16;
                    }
                    if (this.running || Math.abs(this.targetMbps - this.displayMbps) >= 0.05) {
                        this._rafId = requestAnimationFrame(tick);
                    } else {
                        this._rafId = null;
                    }
                };
                this._rafId = requestAnimationFrame(tick);
            },

            async detectClientMeta() {
                try {
                    const res = await fetch(CF_META, { cache: 'no-store' });
                    if (res.ok) {
                        const data = await res.json();
                        this.clientIp = typeof data.clientIp === 'string' && data.clientIp.trim()
                            ? data.clientIp.trim()
                            : 'Detected';
                        this.clientIsp = typeof data.asOrganization === 'string' && data.asOrganization.trim()
                            ? data.asOrganization.trim()
                            : 'Your ISP';

                        const rawColo = data.colo;
                        let coloCode = '';
                        if (typeof rawColo === 'string') {
                            coloCode = rawColo.trim();
                        } else if (rawColo && typeof rawColo === 'object') {
                            coloCode = String(rawColo.iata || rawColo.code || rawColo.city || rawColo.name || '').trim();
                        }

                        const city = typeof data.city === 'string' ? data.city.trim() : '';
                        const country = typeof data.country === 'string' ? data.country.trim() : '';
                        const loc = [city, country].filter(Boolean).join(', ');
                        if (loc && coloCode) {
                            this.serverLocation = `Cloudflare ${loc} (${coloCode})`;
                        } else if (coloCode) {
                            this.serverLocation = `Cloudflare (${coloCode})`;
                        } else if (loc) {
                            this.serverLocation = `Cloudflare Edge • ${loc}`;
                        } else {
                            this.serverLocation = 'Cloudflare Global Edge';
                        }
                        this.metaLoaded = true;
                        return;
                    }
                } catch {}

                // Graceful fallback if Cloudflare meta endpoint is filtered
                try {
                    const res = await fetch('https://ipwho.is/', { cache: 'no-store' });
                    if (res.ok) {
                        const data = await res.json();
                        if (data && data.ip) {
                            this.clientIp = data.ip;
                            this.clientIsp = (data.connection && data.connection.isp) || data.isp || 'Your ISP';
                            const loc = [data.city, data.country_code].filter(Boolean).join(', ');
                            this.serverLocation = loc ? `Cloudflare Edge • ${loc}` : 'Cloudflare Global Edge';
                            this.metaLoaded = true;
                            return;
                        }
                    }
                } catch {}

                this.clientIp = 'Auto-Detected';
                this.clientIsp = 'Direct Browser Connection';
                this.serverLocation = 'Cloudflare Global Edge';
                this.metaLoaded = true;
            },

            stopTest() {
                this._runToken += 1;
                this.running = false;
                for (const ctrl of this._abortControllers) {
                    try { ctrl.abort(); } catch {}
                }
                for (const xhr of this._activeXhrs) {
                    try { xhr.abort(); } catch {}
                }
                this._abortControllers = [];
                this._activeXhrs = [];
                if (this.stage !== 'complete') {
                    this.stage = 'idle';
                    this.targetMbps = 0;
                    this.stageProgress = 0;
                }
            },

            async startTest() {
                if (this.running) return;
                const token = this._runToken + 1;
                this._runToken = token;
                this._abortControllers = [];
                this._activeXhrs = [];

                this.running = true;
                this.errorMsg = '';
                this.pingMs = null;
                this.jitterMs = null;
                this.downloadMbps = null;
                this.uploadMbps = null;
                this.displayMbps = 0;
                this.targetMbps = 0;
                this.stageProgress = 4;
                this._startGaugeAnimation();

                try {
                    // Stage 1: Ping & Jitter
                    this.stage = 'ping';
                    await this._runPingTest(token);
                    if (this._runToken !== token) return;

                    // Stage 2: Multi-connection Parallel Download
                    this.stage = 'download';
                    this.targetMbps = 0;
                    await this._runDownloadTest(token);
                    if (this._runToken !== token) return;

                    // Stage 3: Multi-connection Parallel Upload
                    this.stage = 'upload';
                    this.targetMbps = 0;
                    await this._runUploadTest(token);
                    if (this._runToken !== token) return;

                    // Stage 4: Complete
                    this.stage = 'complete';
                    this.stageProgress = 100;
                    this.targetMbps = this.downloadMbps || 0;
                    this.running = false;
                } catch (err) {
                    if (this._runToken !== token) return;
                    this.running = false;
                    this.stage = 'error';
                    this.targetMbps = 0;
                    this.errorMsg = (err && err.message) || 'Speed test could not reach the test server. Please check your internet connection or disable strict ad blockers for speed.cloudflare.com.';
                    if (window.zynToast) {
                        window.zynToast(this.errorMsg, 'error');
                    }
                }
            },

            async _runPingTest(token) {
                const samples = [];
                const totalProbes = 9; // 1 warm-up + 8 measured
                for (let i = 0; i < totalProbes; i += 1) {
                    if (this._runToken !== token) return;
                    const ctrl = new AbortController();
                    this._abortControllers.push(ctrl);
                    const t0 = performance.now();
                    try {
                        const res = await fetch(`${CF_DOWN}?bytes=0&r=${Math.random()}`, {
                            cache: 'no-store',
                            signal: ctrl.signal,
                        });
                        await res.arrayBuffer();
                        const elapsed = performance.now() - t0;
                        if (i > 0 && elapsed > 0) {
                            samples.push(elapsed);
                            const sorted = [...samples].sort((a, b) => a - b);
                            this.pingMs = sorted[Math.floor(sorted.length / 2)];
                            if (samples.length > 1) {
                                let deltaSum = 0;
                                for (let k = 1; k < samples.length; k += 1) {
                                    deltaSum += Math.abs(samples[k] - samples[k - 1]);
                                }
                                this.jitterMs = deltaSum / (samples.length - 1);
                            } else {
                                this.jitterMs = 0;
                            }
                        }
                    } catch (err) {
                        if (this._runToken !== token) return;
                        if (i === totalProbes - 1 && samples.length === 0) {
                            throw new Error('Unable to reach Cloudflare speed test servers for latency check.');
                        }
                    }
                    this.stageProgress = Math.round(((i + 1) / totalProbes) * 20);
                }
                if (samples.length === 0) {
                    throw new Error('Latency probe failed. Check your network connection.');
                }
                const sorted = [...samples].sort((a, b) => a - b);
                this.pingMs = sorted[Math.min(1, sorted.length - 1)];
            },

            async _runDownloadTest(token) {
                const durationMs = 6000;
                const concurrency = 4;
                const chunkSchedule = [1500000, 4000000, 8000000, 15000000, 25000000];
                const startTime = performance.now();
                const deadline = startTime + durationMs;

                let totalBytes = 0;
                let steadyBytes = 0;
                const warmupMs = 700;
                let steadyStart = null;
                let chunkIdx = 0;
                let anySuccess = false;

                const updateLive = () => {
                    const now = performance.now();
                    const elapsedMs = now - startTime;
                    if (elapsedMs >= warmupMs) {
                        const sec = Math.max(0.15, (now - (steadyStart || startTime)) / 1000);
                        const bytesUsed = steadyStart ? steadyBytes : totalBytes;
                        const mbps = (bytesUsed * 8) / (sec * 1e6);
                        this.targetMbps = mbps;
                        this.downloadMbps = mbps;
                    } else if (totalBytes > 0) {
                        const mbps = (totalBytes * 8) / (Math.max(0.1, elapsedMs / 1000) * 1e6);
                        this.targetMbps = mbps;
                        this.downloadMbps = mbps;
                    }
                    this.stageProgress = 20 + Math.min(40, Math.round((elapsedMs / durationMs) * 40));
                };

                const ticker = setInterval(updateLive, 120);

                const worker = async () => {
                    while (this._runToken === token && performance.now() < deadline) {
                        const bytesToAsk = chunkSchedule[Math.min(chunkIdx, chunkSchedule.length - 1)];
                        chunkIdx += 1;
                        const ctrl = new AbortController();
                        this._abortControllers.push(ctrl);

                        const abortTimer = setTimeout(() => {
                            try { ctrl.abort(); } catch {}
                        }, Math.max(400, deadline - performance.now() + 250));

                        try {
                            const res = await fetch(`${CF_DOWN}?bytes=${bytesToAsk}&r=${Math.random()}`, {
                                cache: 'no-store',
                                signal: ctrl.signal,
                            });
                            if (!res.ok) continue;
                            anySuccess = true;

                            if (res.body && typeof res.body.getReader === 'function') {
                                const reader = res.body.getReader();
                                while (this._runToken === token && performance.now() < deadline) {
                                    const { done, value } = await reader.read();
                                    if (done) break;
                                    if (value && value.byteLength) {
                                        totalBytes += value.byteLength;
                                        const now = performance.now();
                                        if (now - startTime >= warmupMs) {
                                            if (!steadyStart) steadyStart = now;
                                            steadyBytes += value.byteLength;
                                        }
                                    }
                                }
                                try { reader.cancel(); } catch {}
                            } else {
                                const buf = await res.arrayBuffer();
                                totalBytes += buf.byteLength;
                                const now = performance.now();
                                if (now - startTime >= warmupMs) {
                                    if (!steadyStart) steadyStart = now;
                                    steadyBytes += buf.byteLength;
                                }
                            }
                        } catch {
                            // Expected when deadline aborts an in-flight chunk
                        } finally {
                            clearTimeout(abortTimer);
                        }
                    }
                };

                try {
                    await Promise.all(Array.from({ length: concurrency }, () => worker()));
                } finally {
                    clearInterval(ticker);
                }

                if (this._runToken !== token) return;
                if (!anySuccess || totalBytes === 0) {
                    throw new Error('Download stream failed. Please verify internet access.');
                }

                const endTime = performance.now();
                const finalSec = Math.max(0.25, (endTime - (steadyStart || startTime)) / 1000);
                const finalBytes = steadyStart && steadyBytes > 0 ? steadyBytes : totalBytes;
                this.downloadMbps = (finalBytes * 8) / (finalSec * 1e6);
                this.targetMbps = this.downloadMbps;
                this.stageProgress = 60;
            },

            async _runUploadTest(token) {
                const durationMs = 5500;
                const concurrency = 3;
                const payloadSizes = [524288, 1048576, 2097152, 4194304];
                const payloadCache = new Map();
                const getPayload = (size) => {
                    if (!payloadCache.has(size)) {
                        payloadCache.set(size, makeRandomBytes(size));
                    }
                    return payloadCache.get(size);
                };

                const startTime = performance.now();
                const deadline = startTime + durationMs;
                const warmupMs = 600;
                let totalUploaded = 0;
                let steadyUploaded = 0;
                let steadyStart = null;
                let sizeIdx = 0;
                let anyUploadSuccess = false;

                const updateLive = () => {
                    const now = performance.now();
                    const elapsedMs = now - startTime;
                    if (elapsedMs >= warmupMs) {
                        const sec = Math.max(0.15, (now - (steadyStart || startTime)) / 1000);
                        const bytesUsed = steadyStart ? steadyUploaded : totalUploaded;
                        const mbps = (bytesUsed * 8) / (sec * 1e6);
                        this.targetMbps = mbps;
                        this.uploadMbps = mbps;
                    } else if (totalUploaded > 0) {
                        const mbps = (totalUploaded * 8) / (Math.max(0.1, elapsedMs / 1000) * 1e6);
                        this.targetMbps = mbps;
                        this.uploadMbps = mbps;
                    }
                    this.stageProgress = 60 + Math.min(38, Math.round((elapsedMs / durationMs) * 38));
                };

                const ticker = setInterval(updateLive, 120);

                const uploadOnce = (bytes) => new Promise((resolve) => {
                    const xhr = new XMLHttpRequest();
                    this._activeXhrs.push(xhr);
                    let lastLoaded = 0;
                    const timeoutMs = Math.max(500, deadline - performance.now() + 250);
                    const timer = setTimeout(() => {
                        try { xhr.abort(); } catch {}
                        resolve();
                    }, timeoutMs);

                    xhr.upload.onprogress = (evt) => {
                        if (this._runToken !== token) return;
                        const delta = Math.max(0, evt.loaded - lastLoaded);
                        lastLoaded = evt.loaded;
                        if (delta > 0) {
                            anyUploadSuccess = true;
                            totalUploaded += delta;
                            const now = performance.now();
                            if (now - startTime >= warmupMs) {
                                if (!steadyStart) steadyStart = now;
                                steadyUploaded += delta;
                            }
                        }
                    };

                    xhr.onload = () => {
                        clearTimeout(timer);
                        if (xhr.status >= 200 && xhr.status < 400) {
                            anyUploadSuccess = true;
                            const remaining = Math.max(0, bytes.byteLength - lastLoaded);
                            if (remaining > 0) {
                                totalUploaded += remaining;
                                const now = performance.now();
                                if (now - startTime >= warmupMs) {
                                    if (!steadyStart) steadyStart = now;
                                    steadyUploaded += remaining;
                                }
                            }
                        }
                        resolve();
                    };

                    xhr.onerror = () => { clearTimeout(timer); resolve(); };
                    xhr.onabort = () => { clearTimeout(timer); resolve(); };

                    try {
                        xhr.open('POST', `${CF_UP}?r=${Math.random()}`, true);
                        xhr.send(bytes);
                    } catch {
                        clearTimeout(timer);
                        resolve();
                    }
                });

                const worker = async () => {
                    while (this._runToken === token && performance.now() < deadline) {
                        const size = payloadSizes[Math.min(sizeIdx, payloadSizes.length - 1)];
                        sizeIdx += 1;
                        await uploadOnce(getPayload(size));
                    }
                };

                try {
                    await Promise.all(Array.from({ length: concurrency }, () => worker()));
                } finally {
                    clearInterval(ticker);
                }

                if (this._runToken !== token) return;

                if (anyUploadSuccess && totalUploaded > 0) {
                    const endTime = performance.now();
                    const finalSec = Math.max(0.25, (endTime - (steadyStart || startTime)) / 1000);
                    const finalBytes = steadyStart && steadyUploaded > 0 ? steadyUploaded : totalUploaded;
                    this.uploadMbps = (finalBytes * 8) / (finalSec * 1e6);
                    this.targetMbps = this.uploadMbps;
                } else {
                    // Graceful fallback if upload endpoint is blocked by a strict firewall/proxy
                    this.uploadMbps = 0;
                    this.targetMbps = 0;
                }
                this.stageProgress = 98;
            },

            async copyResults() {
                const summary = [
                    'ZynBox Internet Speed Test Results',
                    `Download: ${this.formatMetric(this.downloadMbps)} Mbps`,
                    `Upload: ${this.formatMetric(this.uploadMbps)} Mbps`,
                    `Ping: ${this.formatMetric(this.pingMs, 0)} ms | Jitter: ${this.formatMetric(this.jitterMs, 1)} ms`,
                    `ISP: ${this.clientIsp} | Server: ${this.serverLocation}`,
                    'https://zynbox.duckdns.org/speed-test/',
                ].join('\n');
                try {
                    await navigator.clipboard.writeText(summary);
                    if (window.zynToast) window.zynToast('Speed test results copied!');
                } catch {
                    if (window.zynToast) window.zynToast('Unable to copy to clipboard.', 'error');
                }
            },
        };
    };
})();
