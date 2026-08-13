document.addEventListener("DOMContentLoaded", () => {
  let lapChart = null;
  let selectedFile = null;

  // DOM Elements
  const audioInput = document.getElementById("audio-input");
  const fileNameDisplay = document.getElementById("file-name");
  const dropzone = document.getElementById("dropzone");
  const analysisForm = document.getElementById("analysis-form");
  const analyzeBtn = document.getElementById("analyze-btn");
  const spinner = document.getElementById("spinner");
  const btnText = analyzeBtn.querySelector(".btn-text");
  
  const playerContainer = document.getElementById("player-container");
  const audioPreview = document.getElementById("audio-preview");

  const processingBadge = document.getElementById("processing-badge");
  const transcriptText = document.getElementById("transcript-text");
  const emotionBadge = document.getElementById("emotion-badge");
  const emotionIcon = document.getElementById("emotion-icon");
  const emotionLabel = document.getElementById("emotion-label");
  const confidenceVal = document.getElementById("confidence-val");

  const mismatchFlagContainer = document.getElementById("mismatch-flag-container");
  const mismatchText = document.getElementById("mismatch-text");

  const barStressed = document.getElementById("bar-stressed");
  const barCalm = document.getElementById("bar-calm");
  const barTired = document.getElementById("bar-tired");
  const pctStressed = document.getElementById("pct-stressed");
  const pctCalm = document.getElementById("pct-calm");
  const pctTired = document.getElementById("pct-tired");

  const deltaText = document.getElementById("delta-text");
  const telLaptime = document.getElementById("tel-laptime");
  const telAvglap = document.getElementById("tel-avglap");
  const telSpeed = document.getElementById("tel-speed");

  const lapInput = document.getElementById("lap-input");
  const driverInput = document.getElementById("driver-input");
  const radioSelect = document.getElementById("radio-select");

  // Initialize Lap-Time Chart & Radio Selection
  initChart();
  loadLapData("VER");
  loadRadioList("VER");

  // Driver Change listener
  driverInput.addEventListener("change", (e) => {
    loadLapData(e.target.value);
    loadRadioList(e.target.value);
  });

  // Radio Select listener
  radioSelect.addEventListener("change", (e) => {
    const url = e.target.value;
    if (url) {
      selectedFile = null;
      fileNameDisplay.textContent = "F1 Live Radio Clip Selected";
      audioPreview.src = url;
      playerContainer.classList.remove("hidden");
      // Pick a random lap from the active range (e.g. 30-36) or default to 34 for stress correlation demo
      lapInput.value = 34;
    }
  });

  // File Upload Handlers
  dropzone.addEventListener("click", () => audioInput.click());

  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });

  dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("dragover");
  });

  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    if (e.dataTransfer.files.length > 0) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  });

  audioInput.addEventListener("change", (e) => {
    if (e.target.files.length > 0) {
      handleFileSelect(e.target.files[0]);
    }
  });

  function handleFileSelect(file) {
    selectedFile = file;
    fileNameDisplay.textContent = file.name;
    
    // Set Audio Preview
    const audioUrl = URL.createObjectURL(file);
    audioPreview.src = audioUrl;
    playerContainer.classList.remove("hidden");
  }

  // Preset Audio Buttons
  document.querySelectorAll(".preset-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const presetType = btn.getAttribute("data-preset");
      loadPresetAudio(presetType);
    });
  });

  function loadPresetAudio(type) {
    let mockBlob;
    let name;

    // Create synthetic WAV header + audio buffer for demo testing
    const sampleRate = 8000;
    const duration = 2; // seconds
    const numSamples = sampleRate * duration;
    const buffer = new ArrayBuffer(44 + numSamples);
    const view = new DataView(buffer);

    // Basic WAV Header
    writeString(view, 0, 'RIFF');
    view.setUint32(4, 36 + numSamples, true);
    writeString(view, 8, 'WAVE');
    writeString(view, 12, 'fmt ');
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate, true);
    view.setUint16(32, 1, true);
    view.setUint16(34, 8, true);
    writeString(view, 36, 'data');
    view.setUint32(40, numSamples, true);

    // Tone generation based on preset
    let freq = type === 'sample1' ? 440 : (type === 'sample2' ? 220 : 660);
    for (let i = 0; i < numSamples; i++) {
      const sample = Math.sin(2 * Math.PI * freq * (i / sampleRate)) * 127 + 128;
      view.setUint8(44 + i, sample);
    }

    mockBlob = new Blob([buffer], { type: 'audio/wav' });

    if (type === 'sample1') {
      name = "radio_ver_lap34_boxbox.wav";
      lapInput.value = 34;
    } else if (type === 'sample2') {
      name = "radio_ver_lap12_tiredelta.wav";
      lapInput.value = 12;
    } else {
      name = "radio_ver_lap33_traffic.wav";
      lapInput.value = 33;
    }

    const file = new File([mockBlob], name, { type: 'audio/wav' });
    handleFileSelect(file);
  }

  function writeString(view, offset, string) {
    for (let i = 0; i < string.length; i++) {
      view.setUint8(offset + i, string.charCodeAt(i));
    }
  }

  // Form Submission
  analysisForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const recordingUrl = radioSelect.value;
    if (!selectedFile && !recordingUrl) {
      alert("Please upload a driver radio audio file or select an F1 CDN radio call first.");
      return;
    }

    // Set UI to loading state
    setLoadingState(true);

    const formData = new FormData();
    if (selectedFile) {
      formData.append("audio_file", selectedFile);
    } else {
      formData.append("recording_url", recordingUrl);
    }
    formData.append("lap_number", lapInput.value || 34);
    formData.append("driver", driverInput.value || "VER");

    try {
      const response = await fetch("/api/analyze", {
        method: "POST",
        body: formData
      });

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`);
      }

      const data = await response.json();
      renderAnalysisResults(data);

    } catch (err) {
      console.error("Analysis Error:", err);
      alert("Analysis failed: " + err.message + ". Check server logs.");
    } finally {
      setLoadingState(false);
    }
  });

  function setLoadingState(isLoading) {
    if (isLoading) {
      spinner.classList.remove("hidden");
      btnText.textContent = "ANALYZING AUDIO & STRESS...";
      analyzeBtn.disabled = true;
      processingBadge.textContent = "ANALYZING...";
      processingBadge.className = "badge-status analyzing";
    } else {
      spinner.classList.add("hidden");
      btnText.textContent = "RUN HF STT & EMOTION ANALYSIS";
      analyzeBtn.disabled = false;
      processingBadge.textContent = "ANALYSIS COMPLETE";
      processingBadge.className = "badge-status idle";
    }
  }

  function renderAnalysisResults(data) {
    // 1. Transcript
    transcriptText.textContent = `"${data.transcript}"`;

    // 2. Emotion Badge & Confidence
    const emotion = data.emotion || { label: "calm", confidence: 0.9 };
    const label = (emotion.label || "calm").toLowerCase();
    const confPct = Math.round((emotion.confidence || 0) * 100);

    emotionBadge.className = `emotion-badge ${label}`;
    emotionLabel.textContent = label.toUpperCase();
    confidenceVal.textContent = `${confPct}%`;

    if (label === "stressed") {
      emotionIcon.textContent = "🔴";
    } else if (label === "tired") {
      emotionIcon.textContent = "🟡";
    } else {
      emotionIcon.textContent = "🟢";
    }

    // 3. Probability Bars
    let stressedScore = 0, calmScore = 0, tiredScore = 0;
    if (emotion.all_scores && Array.isArray(emotion.all_scores)) {
      emotion.all_scores.forEach(item => {
        const l = item.label.toLowerCase();
        if (l === "stressed") stressedScore = item.score;
        else if (l === "calm") calmScore = item.score;
        else if (l === "tired") tiredScore = item.score;
      });
    } else {
      if (label === "stressed") stressedScore = emotion.confidence;
      else if (label === "tired") tiredScore = emotion.confidence;
      else calmScore = emotion.confidence;
    }

    const sPct = Math.round(stressedScore * 100);
    const cPct = Math.round(calmScore * 100);
    const tPct = Math.round(tiredScore * 100);

    barStressed.style.width = `${sPct}%`;
    barCalm.style.width = `${cPct}%`;
    barTired.style.width = `${tPct}%`;

    pctStressed.textContent = `${sPct}%`;
    pctCalm.textContent = `${cPct}%`;
    pctTired.textContent = `${tPct}%`;

    // Cross-check text sentiment
    const sentiment = data.text_sentiment || { label: "neutral" };
    const sentimentLabel = sentiment.label.toLowerCase();

    if (label === "stressed" && (sentimentLabel === "neutral" || sentimentLabel === "positive")) {
      mismatchFlagContainer.classList.remove("hidden");
      mismatchText.textContent = `Tone suggests stress, words seem ${sentimentLabel}`;
    } else if (label === "calm" && sentimentLabel === "negative") {
      mismatchFlagContainer.classList.remove("hidden");
      mismatchText.textContent = `Tone seems calm, but words are negative`;
    } else {
      mismatchFlagContainer.classList.add("hidden");
    }

    // 4. Telemetry Context
    const ctx = data.lap_time_context || {};
    const lapNum = data.lap_number || 34;

    telLaptime.textContent = ctx.this_lap_time ? `${ctx.this_lap_time}s` : "--";
    telAvglap.textContent = ctx.driver_avg_lap_time ? `${ctx.driver_avg_lap_time}s` : "--";
    telSpeed.textContent = ctx.top_speed ? `${ctx.top_speed} km/h` : "--";

    if (ctx.delta_to_avg && ctx.delta_to_avg > 0) {
      deltaText.innerHTML = `<span style="color: var(--f1-red);">⚠️ Lap ${lapNum}: +${ctx.delta_to_avg}s SLOWER than driver baseline avg. Stress lines up with lap dip!</span>`;
    } else if (ctx.delta_to_avg) {
      deltaText.innerHTML = `<span style="color: var(--emerald-green);">✅ Lap ${lapNum}: ${Math.abs(ctx.delta_to_avg)}s FASTER than driver baseline avg. Optimal pace maintained.</span>`;
    } else {
      deltaText.textContent = `Lap ${lapNum} analyzed. Normal telemetry variance.`;
    }

    // 5. Update Chart Highlight
    updateChartHighlight(lapNum, label);
  }

  // Chart.js Functions
  function initChart() {
    const ctx = document.getElementById("lapChart").getContext("2d");
    lapChart = new Chart(ctx, {
      type: "line",
      data: {
        labels: [],
        datasets: [{
          label: "Lap Time (seconds)",
          data: [],
          borderColor: "#00f0ff",
          backgroundColor: "rgba(0, 240, 255, 0.08)",
          borderWidth: 2,
          pointRadius: 4,
          pointBackgroundColor: "#00f0ff",
          fill: true,
          tension: 0.25
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            labels: { color: "#8a9bb0", font: { family: "Space Mono" } }
          },
          tooltip: {
            callbacks: {
              label: (item) => ` Lap ${item.label}: ${item.raw}s`
            }
          }
        },
        scales: {
          x: {
            grid: { color: "rgba(255,255,255,0.05)" },
            ticks: { color: "#8a9bb0", font: { family: "Space Mono" } },
            title: { display: true, text: "LAP NUMBER", color: "#8a9bb0", font: { family: "Space Mono" } }
          },
          y: {
            grid: { color: "rgba(255,255,255,0.05)" },
            ticks: { color: "#8a9bb0", font: { family: "Space Mono" } },
            title: { display: true, text: "TIME (S)", color: "#8a9bb0", font: { family: "Space Mono" } }
          }
        }
      }
    });
  }

  async function loadLapData(driver) {
    try {
      const res = await fetch(`/api/laptimes/${driver}`);
      if (!res.ok) return;
      const data = await res.json();
      
      const labels = data.laps.map(l => l.lap);
      const times = data.laps.map(l => l.time);

      lapChart.data.labels = labels;
      lapChart.data.datasets[0].data = times;
      lapChart.data.datasets[0].pointBackgroundColor = labels.map(() => "#00f0ff");
      lapChart.data.datasets[0].pointRadius = labels.map(() => 4);
      lapChart.update();

    } catch (err) {
      console.warn("Could not load lap chart data:", err);
    }
  }

  function updateChartHighlight(analyzedLap, moodLabel) {
    if (!lapChart) return;

    const labels = lapChart.data.labels;
    const pointColors = [];
    const pointRadii = [];

    const highlightColor = moodLabel === "stressed" ? "#ff1801" : (moodLabel === "tired" ? "#ffb800" : "#00ff66");

    labels.forEach(lap => {
      if (parseInt(lap) === parseInt(analyzedLap)) {
        pointColors.push(highlightColor);
        pointRadii.push(9);
      } else {
        pointColors.push("#00f0ff");
        pointRadii.push(4);
      }
    });

    lapChart.data.datasets[0].pointBackgroundColor = pointColors;
    lapChart.data.datasets[0].pointRadius = pointRadii;
    lapChart.update();
  }

  async function loadRadioList(driver) {
    try {
      const res = await fetch(`/api/radio/${driver}`);
      if (!res.ok) return;
      const data = await res.json();

      // Clear previous options except default placeholder
      radioSelect.innerHTML = '<option value="">-- Load or Upload Custom Below --</option>';

      data.forEach(item => {
        const option = document.createElement("option");
        option.value = item.recording_url;
        
        // Parse date for cleaner display: e.g. 2023-09-03T12:58:03 -> 12:58:03
        let timeLabel = item.date;
        try {
          const parts = item.date.split("T");
          if (parts.length > 1) {
            timeLabel = parts[1].split(".")[0];
          }
        } catch (e) {}

        option.textContent = `Radio - ${timeLabel}`;
        radioSelect.appendChild(option);
      });

    } catch (err) {
      console.warn("Could not load radio list:", err);
    }
  }
});
