var gate = document.getElementById("gate");
var store = document.getElementById("store");
var err = document.getElementById("gateErr");
var BOT = "steppersworldbot";

function decodeCatalog(code) {
  // base64 -> bytes
  var chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  var clean = SW_DATA.replace(/[^A-Za-z0-9+\/]/g, "");
  var vals = [];
  for (var i = 0; i < clean.length; i++) {
    var v = chars.indexOf(clean[i]);
    if (v >= 0) vals.push(v);
  }
  var bytes = [];
  for (var b = 0; b < vals.length; b += 4) {
    var n = (vals[b] << 18) + ((vals[b+1] || 0) << 12) + ((vals[b+2] || 0) << 6) + (vals[b+3] || 0);
    bytes.push((n >> 16) & 255);
    if (vals[b+2] !== undefined) bytes.push((n >> 8) & 255);
    if (vals[b+3] !== undefined) bytes.push(n & 255);
  }
  // XOR with the invite code
  for (var i = 0; i < bytes.length; i++) {
    bytes[i] = bytes[i] ^ code.charCodeAt(i % code.length);
  }
  // UTF-8 bytes -> text
  try { return JSON.parse(new TextDecoder().decode(new Uint8Array(bytes))); }
  catch (e) { return null; }
}

function buildStore(data) {
  var grid = document.getElementById("grid");
  data.products.forEach(function (p) {
    var card = document.createElement("div");
    card.className = "card";
    card.innerHTML =
      '<div class="thumb" style="background:' + p.grad + '">' + p.emoji + "</div>" +
      '<div class="info">' +
        '<div class="name">' + p.name + "</div>" +
        '<div class="meta">' + p.brand + "</div>" +
        '<div class="sizes">' + p.sizes.map(function (s) { return '<span class="size" data-s="' + s + '">' + s + "</span>"; }).join("") + "</div>" +
        '<div class="row"><span class="price">' + p.price + '</span><button class="order-btn">ORDER</button></div>' +
      "</div>";
    var pickedSize = null;
    card.querySelectorAll(".size").forEach(function (el) {
      el.addEventListener("click", function () {
        card.querySelectorAll(".size").forEach(function (x) { x.classList.remove("sel"); });
        el.classList.add("sel");
        pickedSize = el.getAttribute("data-s");
      });
    });
    card.querySelector(".order-btn").addEventListener("click", function () {
      var msg = "Hi SteppersWorld! I want to order:%0A" + p.name + " (" + p.brand + ")%0ASize: " + (pickedSize || "not picked") + "%0APrice: " + p.price;
      var toast = document.createElement("div");
      toast.className = "toast";
      toast.textContent = pickedSize ? "Opening Telegram to place your order..." : "Pick a size first, then order.";
      document.body.appendChild(toast);
      setTimeout(function () { toast.remove(); }, 2600);
      if (pickedSize) window.open("https://t.me/" + BOT + "?text=" + msg, "_blank");
    });
    grid.appendChild(card);
  });
}

function unlock() {
  var code = document.getElementById("codeInput").value.trim().toUpperCase();
  var data = decodeCatalog(code);
  if (data && data.products) {
    try { localStorage.setItem("sw_session", code); } catch (e) {}
    err.textContent = "";
    buildStore(data);
    gate.classList.add("hidden");
    store.classList.remove("hidden");
  } else {
    err.textContent = "Invalid or expired code. Request access via the Telegram bot.";
  }
}
document.getElementById("unlockBtn").addEventListener("click", unlock);
document.getElementById("codeInput").addEventListener("keydown", function (e) { if (e.key === "Enter") unlock(); });
