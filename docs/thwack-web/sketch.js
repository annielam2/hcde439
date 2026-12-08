// Thwack (web side)
// Listens for "DRUM" / "CRASH" lines from the Arduino over Web Serial,
// plays the matching sound, and flashes the screen in the same color as the RGB LED.
// Open with Live Server in Chrome or Edge (Web Serial only works in Chromium browsers).

const BAUD_RATE = 9600; // must match Serial.begin() in thwack.ino

// Put your sound files in a "sounds" folder next to this file
const sounds = {
  DRUM: new Audio("sounds/drum.wav"),
  CRASH: new Audio("sounds/crash.wav"),
};

// Screen flash color for each hit (matches the RGB LED)
const colors = {
  DRUM: [0, 80, 255],
  CRASH: [255, 140, 0],
};

let port;
let connectBtn;
let lastHit = null;   // "DRUM" or "CRASH"
let hitTime = 0;      // millis() when it happened
let hitCount = 0;

function setup() {
  createCanvas(windowWidth, windowHeight);
  textAlign(CENTER, CENTER);

  port = createSerial();

  // Clicking Connect also counts as the "user gesture" browsers require before playing audio
  connectBtn = createButton("Connect to Thwack");
  connectBtn.position(20, 20);
  connectBtn.mousePressed(onConnectButtonClicked);
}

function draw() {
  // Handle every complete line waiting in the serial buffer
  let line = port.readUntil("\n");
  while (line.length > 0) {
    handleMessage(line.trim());
    line = port.readUntil("\n");
  }

  // Background flash that fades over 300 ms
  background(17);
  if (lastHit) {
    const fade = constrain(1 - (millis() - hitTime) / 300, 0, 1);
    const [r, g, b] = colors[lastHit];
    background(r * fade + 17 * (1 - fade), g * fade + 17 * (1 - fade), b * fade + 17 * (1 - fade));
  }

  fill(255);
  textSize(min(width, height) / 6);
  text(lastHit ? lastHit + "!" : "THWACK", width / 2, height / 2);
  textSize(18);
  fill(180);
  text(port.opened() ? "Hits: " + hitCount : "Click Connect, then pick your Arduino's port",
       width / 2, height / 2 + min(width, height) / 6);

  connectBtn.html(port.opened() ? "Disconnect" : "Connect to Thwack");
}

function handleMessage(msg) {
  const sound = sounds[msg];
  if (!sound) return; // ignore anything else (like DEBUG prints)

  // Play a copy so quick hits can overlap instead of cutting each other off
  sound.cloneNode().play();

  lastHit = msg;
  hitTime = millis();
  hitCount++;
}

function onConnectButtonClicked() {
  if (!port.opened()) {
    port.open(BAUD_RATE);
  } else {
    port.close();
  }
}

function windowResized() {
  resizeCanvas(windowWidth, windowHeight);
}
