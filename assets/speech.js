/*
 * Pronunciation buttons using the browser's built-in speech synthesis
 * (Web Speech API). No audio files and no network needed: the voice comes
 * from the operating system. If the browser has no English voice or no
 * speech support, no buttons are added.
 *
 *   window.Speech.buttons("Could you clarify the input?")  -> <span> with 🔊 and 🐢
 */
(function () {
  "use strict";

  const supported = "speechSynthesis" in window && "SpeechSynthesisUtterance" in window;
  let voice = null;

  function pickVoice() {
    const voices = window.speechSynthesis.getVoices();
    const english = voices.filter((v) => /^en[-_]/i.test(v.lang));
    voice =
      english.find((v) => /en[-_]US/i.test(v.lang) && v.localService) ||
      english.find((v) => /en[-_]US/i.test(v.lang)) ||
      english[0] ||
      null;
  }

  if (supported) {
    pickVoice();
    window.speechSynthesis.addEventListener?.("voiceschanged", pickVoice);
  }

  function speak(text, rate) {
    if (!supported) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = voice ? voice.lang : "en-US";
    if (voice) utterance.voice = voice;
    utterance.rate = rate;
    window.speechSynthesis.speak(utterance);
  }

  function makeButton(label, symbol, text, rate) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "speak-button";
    button.textContent = symbol;
    button.title = label;
    button.setAttribute("aria-label", `${label}: ${text}`);
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      speak(text, rate);
    });
    return button;
  }

  function buttons(text) {
    const wrap = document.createElement("span");
    wrap.className = "speak-buttons";
    if (!supported || !text) return wrap;
    wrap.append(makeButton("تلفظ", "🔊", text, 0.95), makeButton("تلفظ آهسته", "🐢", text, 0.65));
    return wrap;
  }

  window.Speech = { supported, speak, buttons };
})();
