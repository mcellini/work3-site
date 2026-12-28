(function () {
  // Meta pixel ID comes from site/data/analytics.json via window.WORK3_ANALYTICS.
  // While the value still starts with REPLACE_WITH_, this file must not load
  // fbevents.js and must not call fbq, even after cookie consent.
  // Once a real ID is set, the pixel still loads only after Accept.
  var analytics = window.WORK3_ANALYTICS || {};
  var META_PIXEL_ID = analytics.metaPixelId || "REPLACE_WITH_META_PIXEL_ID";
  var CONSENT_KEY = "work3-meta-consent";

  function pixelReady() {
    return !!META_PIXEL_ID && META_PIXEL_ID.indexOf("REPLACE_WITH_") !== 0;
  }

  function consent() {
    try {
      return localStorage.getItem(CONSENT_KEY);
    } catch (err) {
      return null;
    }
  }

  function setConsent(value) {
    try {
      localStorage.setItem(CONSENT_KEY, value);
    } catch (err) {
      /* storage unavailable: keep the pixel off */
    }
  }

  function loadMeta() {
    if (!pixelReady()) return;
    if (window.__work3Meta) return;
    window.__work3Meta = true;
    !(function (f, b, e, v, n, t, s) {
      if (f.fbq) return;
      n = f.fbq = function () {
        n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
      };
      if (!f._fbq) f._fbq = n;
      n.push = n;
      n.loaded = true;
      n.version = "2.0";
      n.queue = [];
      t = b.createElement(e);
      t.async = true;
      t.src = v;
      s = b.getElementsByTagName(e)[0];
      s.parentNode.insertBefore(t, s);
    })(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");
    window.fbq("init", META_PIXEL_ID);
    window.fbq("track", "PageView");
  }

  function track(name, meta) {
    if (window.umami && typeof window.umami.track === "function") {
      window.umami.track(name);
    }
    if (pixelReady() && consent() === "accept" && meta) {
      loadMeta();
      if (meta === "Lead" || meta === "CompleteRegistration") window.fbq("track", meta);
      else window.fbq("trackCustom", meta);
    }
  }

  function campaignParams(params) {
    var incoming = new URLSearchParams(window.location.search);
    incoming.forEach(function (value, key) {
      if (key.indexOf("utm_") === 0) params.set(key, value);
    });
    if (incoming.get("fbclid")) params.set("fbclid", incoming.get("fbclid"));
    if (!params.get("utm_source")) params.set("utm_source", "work3-site");
    return params;
  }

  var banner = document.getElementById("cookie-banner");
  function showBanner() {
    if (!banner) return;
    banner.hidden = false;
  }
  function hideBanner() {
    if (!banner) return;
    banner.hidden = true;
  }
  if (banner) {
    if (consent() === "accept") loadMeta();
    else if (consent() !== "reject") showBanner();
    document.getElementById("cookie-accept").addEventListener("click", function () {
      setConsent("accept");
      hideBanner();
      loadMeta();
    });
    document.getElementById("cookie-reject").addEventListener("click", function () {
      setConsent("reject");
      hideBanner();
    });
  }
  var settings = document.getElementById("cookie-settings");
  if (settings) {
    settings.addEventListener("click", function () {
      showBanner();
      var accept = document.getElementById("cookie-accept");
      if (accept) accept.focus();
    });
  }

  if (document.body.dataset.page === "thanks") {
    try {
      if (!sessionStorage.getItem("work3-enquiry-tracked")) {
        sessionStorage.setItem("work3-enquiry-tracked", "1");
        track("enquiry_submit", "enquiry_submit");
      }
    } catch (err) {
      track("enquiry_submit", "enquiry_submit");
    }
  }

  var nav = document.getElementById("site-nav");
  var toggle = document.querySelector(".nav-toggle");
  if (nav && toggle) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.textContent = open ? "Close" : "Menu";
    });
  }

  var dropdown = document.querySelector(".dropdown");
  var dropBtn = document.querySelector(".dropdown-toggle");
  if (dropdown && dropBtn) {
    dropBtn.addEventListener("click", function () {
      var open = dropdown.classList.toggle("is-open");
      dropBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    if (dropdown) dropdown.classList.remove("is-open");
    if (dropBtn) dropBtn.setAttribute("aria-expanded", "false");
    if (nav && nav.classList.contains("is-open")) {
      nav.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
      toggle.textContent = "Menu";
    }
  });

  function emailOk(value) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
  }

  document.querySelectorAll(".subscribe-form").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var input = form.querySelector('input[type="email"]');
      var error = form.querySelector(".form-error");
      var button = form.querySelector("button[type='submit']");
      if (!input || !emailOk(input.value.trim())) {
        if (error) {
          error.hidden = false;
          error.scrollIntoView({ block: "center" });
        }
        if (input) {
          input.setAttribute("aria-invalid", "true");
          input.focus();
        }
        return;
      }
      if (error) error.hidden = true;
      input.removeAttribute("aria-invalid");
      if (button) {
        button.disabled = true;
        button.textContent = "Continuing...";
      }
      var params = campaignParams(new URLSearchParams());
      params.set("email", input.value.trim());
      track("subscribe_click", "Lead");
      if (form.getAttribute("data-convert") === "1") {
        track("join_subscribe", "CompleteRegistration");
      }
      window.setTimeout(function () {
        window.location.assign("https://wrk3.substack.com/subscribe?" + params.toString());
      }, 180);
    });
  });

  document.querySelectorAll("a.paid-subscribe").forEach(function (link) {
    link.addEventListener("click", function () {
      var url = new URL(link.href);
      campaignParams(url.searchParams);
      link.href = url.toString();
      track("paid_subscribe_click", "Lead");
    });
  });

  var enquiry = document.querySelector(".enquiry-form");
  if (enquiry) {
    var topicMap = {
      partnership: "Sponsorship",
      sponsorship: "Sponsorship",
      speaking: "Talks/workshops",
      workshop: "Talks/workshops",
      research: "Custom research",
      advisory: "Other",
      press: "Other",
      other: "Other"
    };
    var topic = (new URLSearchParams(window.location.search).get("topic") || "").toLowerCase();
    enquiry.enquiry.value = topicMap[topic] || "Other";
    function setSubject() {
      enquiry._subject.value = "Work3 website enquiry: " + (enquiry.enquiry.value || "Other");
    }
    setSubject();
    enquiry.enquiry.addEventListener("change", setSubject);
    enquiry.addEventListener("submit", function (event) {
      event.preventDefault();
      if (!enquiry.checkValidity()) {
        enquiry.reportValidity();
        return;
      }
      enquiry._replyto.value = enquiry.email.value;
      setSubject();
      var button = enquiry.querySelector("button[type='submit']");
      var error = enquiry.querySelector(".form-error");
      if (button) button.disabled = true;
      if (error) error.hidden = true;
      fetch("https://formsubmit.co/ajax/hello@work3.ai", {
        method: "POST",
        body: new FormData(enquiry),
        headers: { Accept: "application/json" }
      })
        .then(function (res) {
          if (!res.ok) throw new Error("status");
          return res.json().catch(function () {
            return {};
          });
        })
        .then(function (data) {
          if (data && data.success === false) throw new Error("rejected");
          window.location.assign("/thanks/");
        })
        .catch(function () {
          if (button) button.disabled = false;
          if (error) error.hidden = false;
        });
    });
  }

  document.querySelectorAll(".lite-video").forEach(function (button) {
    button.addEventListener("click", function () {
      var id = button.getAttribute("data-youtube-id") || "";
      if (!/^[A-Za-z0-9_-]{11}$/.test(id)) return;
      var frame = document.createElement("iframe");
      frame.className = "video-frame";
      frame.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1";
      frame.title = button.getAttribute("data-title") || "Video";
      frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      frame.allowFullscreen = true;
      button.replaceWith(frame);
    });
  });

  var essayRoot = document.getElementById("essay-list");
  if (essayRoot) {
    var cards = Array.prototype.slice.call(essayRoot.querySelectorAll(".essay-card"));
    var empty = document.getElementById("essay-empty");
    var more = document.getElementById("essay-more");
    var shown = 12;
    function selected(id) {
      var el = document.getElementById(id);
      return el ? el.value : "all";
    }
    function matches(card) {
      var topic = selected("filter-topic");
      var author = selected("filter-author");
      var access = selected("filter-access");
      if (topic !== "all" && card.getAttribute("data-topic") !== topic) return false;
      if (author !== "all" && (card.getAttribute("data-authors") || "").split(" ").indexOf(author) === -1) return false;
      if (access !== "all" && card.getAttribute("data-access") !== access) return false;
      return true;
    }
    function apply() {
      var hits = cards.filter(matches);
      cards.forEach(function (card) {
        card.hidden = true;
      });
      hits.forEach(function (card, index) {
        card.hidden = index >= shown;
      });
      if (empty) empty.hidden = hits.length !== 0;
      if (more) more.hidden = hits.length <= shown;
    }
    ["filter-topic", "filter-author", "filter-access"].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) {
        el.addEventListener("change", function () {
          shown = 12;
          apply();
        });
      }
    });
    if (more) {
      more.addEventListener("click", function () {
        shown += 12;
        apply();
      });
    }
    var topicParam = new URLSearchParams(window.location.search).get("topic");
    var topicSelect = document.getElementById("filter-topic");
    if (topicParam && topicSelect) {
      var match = Array.prototype.some.call(topicSelect.options, function (option) {
        return option.value === topicParam;
      });
      if (match) topicSelect.value = topicParam;
    }
    apply();
  }

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("section.band-dark").forEach(function (band) {
    if (band.querySelector(".hero-field, .chapter-field")) return;
    var field = document.createElement("div");
    var isHero = band.classList.contains("hero");
    field.className = isHero ? "hero-field" : "chapter-field";
    field.setAttribute("aria-hidden", "true");
    var canvas = document.createElement("canvas");
    canvas.className = "hero-canvas";
    field.appendChild(canvas);
    if (isHero) {
      var mark = document.createElement("img");
      mark.className = "hero-mark";
      mark.alt = "";
      mark.src = "/assets/work3-symbol-transparent.png";
      field.appendChild(mark);
    }
    band.insertBefore(field, band.firstChild);
    var compact = window.matchMedia("(max-width: 860px)").matches;
    if (!reduceMotion) mountFilaments(canvas, isHero ? (compact ? 8 : 14) : (compact ? 4 : 7), false);
    else if (isHero) mountFilaments(canvas, compact ? 6 : 8, true);
  });
  if (!reduceMotion && "IntersectionObserver" in window) {
    var revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-in");
        revealObserver.unobserve(entry.target);
      });
    }, { threshold: 0 });
    document.querySelectorAll("main > section").forEach(function (section) {
      if (section.classList.contains("hero")) return;
      section.classList.add("reveal");
      revealObserver.observe(section);
    });
    window.setTimeout(function () {
      document.querySelectorAll("main > section.reveal:not(.is-in)").forEach(function (section) {
        section.classList.add("is-in");
      });
    }, 1200);
  }

  function mountFilaments(canvas, count, still) {
    var ctx = canvas.getContext("2d");
    if (!ctx) return;
    var dpr = Math.min(window.devicePixelRatio || 1, still ? 1.25 : 1.5);
    var lines = [];
    var i;
    for (i = 0; i < (count || 14); i++) {
      lines.push({
        y: 0.15 + Math.random() * 0.7,
        amp: 10 + Math.random() * 28,
        freq: 0.003 + Math.random() * 0.006,
        speed: 0.12 + Math.random() * 0.28,
        phase: Math.random() * Math.PI * 2,
        coral: i % 4 === 0
      });
    }
    function resize() {
      var box = canvas.parentElement.getBoundingClientRect();
      canvas.width = Math.max(1, box.width) * dpr;
      canvas.height = Math.max(1, box.height) * dpr;
    }
    resize();
    window.addEventListener("resize", resize);
    var alive = true;
    var raf = 0;
    function frame(t) {
      if (!alive) return;
      var w = canvas.width;
      var h = canvas.height;
      ctx.clearRect(0, 0, w, h);
      lines.forEach(function (line) {
        ctx.beginPath();
        ctx.strokeStyle = line.coral ? "rgba(255,31,79,0.45)" : "rgba(243,16,157,0.38)";
        ctx.lineWidth = 1.25 * dpr;
        var x;
        for (x = 0; x <= w; x += 6 * dpr) {
          var y = line.y * h + Math.sin(x * line.freq + t * 0.001 * line.speed + line.phase) * line.amp * dpr;
          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
      });
      if (!still) raf = requestAnimationFrame(frame);
    }
    if (still) {
      frame(0);
      window.addEventListener("resize", function () {
        resize();
        frame(0);
      });
      return;
    }
    if ("IntersectionObserver" in window) {
      var observer = new IntersectionObserver(function (entries) {
        var on = entries[0].isIntersecting;
        if (on && !alive) {
          alive = true;
          raf = requestAnimationFrame(frame);
        }
        if (!on) {
          alive = false;
          cancelAnimationFrame(raf);
        }
      });
      observer.observe(canvas);
    }
    raf = requestAnimationFrame(frame);
  }
})();
