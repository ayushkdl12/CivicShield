# Alert 360 — Project Implementation Checklist

**Alert 360** is a public safety and community protection platform based on SDG Goal 16 (*Peace, Justice & Strong Institutions*). It integrates AI-powered CCTV public monitoring (hazard, fight, weapon & license plate detection) with real-time notifications to police, government security agencies, and hospitals, alongside personal safety features for citizens.

---

## Phase 1: Core Environment & Infrastructure Setup
- [x] **Project & Firebase Setup:** Flutter project initialized with Firebase Core & Firebase Auth configured for iOS & Android.
- [x] **iOS Build & Dependencies:** CocoaPods dependencies synced, deployment target updated to iOS 14.0+, and `Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform)` configured.
- [ ] **Package Additions:** Add essential packages to `pubspec.yaml`:
  - `geolocator` & `google_maps_flutter` (Live location & map view)
  - `camera` & `video_player` (Live self-recording & media preview)
  - `flutter_animate` (Staggered list animations)
  - `cloud_firestore` & `firebase_storage` (Incident data & evidence uploads)

---

## Phase 2: Theme System & Custom Navigation
- [x] **Color System (Civic/Official Aesthetic):**
  - Primary: Deep Charcoal / Navy (`#000101`)
  - Alert Accent: Emergency Red (`#B51A1E`)
  - Surface: Warm Off-White (`#FBF9F6`)
- [x] **Typography & Styling:** Set condensed, weighted sans-serif headers and clean body text hierarchy.
- [x] **Custom Bottom Navigation Bar:**
  - 5 Navigation items (Home, Alerts, SOS, Record, Profile).
  - Raised, glowing center **SOS Button** styling.
  - Smooth tab switching.

---

## Phase 3: Screen Development & Features

### 1. Splash & Onboarding
- [ ] **Splash Screen:** Dark navy background with "Alert 360" wordmark, tagline ("Peace. Justice. Strong Institutions."), and subtle logo mark animation.
- [ ] **Onboarding Flow (3 Slides):** Flat editorial illustrations covering CCTV Hazard Detection, Real-time Agency Dispatch, and Personal Safety tools.

### 2. Authentication
- [x] **Sign In & Sign Up Flow:** Dual-mode auth screen with full name, email, password, confirm password, password visibility toggles, and official civic safety network badge.
- [x] **Forgot Password:** Interactive modal dialog calling `sendPasswordResetEmail` with email validation and user feedback.
- [x] **Alternative Sign In:** Google Sign-In & Emergency Guest Access.

### 3. Home Dashboard (Asymmetric Grid)
- [x] **Live Safety Status Card:** Interactive card displaying nearby CCTV-monitored zones, live status dot, and timestamp.
- [x] **Quick Action Cards:** SOS, Report Incident, Record & Send Video, Live Alerts.

### 4. Emergency SOS Feature (Target Core Feature)
- [x] **SOS Screen UI:** Full-screen view with a dominant, tactile hold-to-activate button (with visual depth).
- [x] **Live Location Sharing:** Real-time GPS stream display.
- [x] **Countdown & Auto-Dispatch:** 5-second cancelable countdown state before dispatching emergency alerts to police and family chips.
- [x] **Emergency Contact Chips:** Connected target chips for Police (100), Ambulance (102), and Family contacts.

### 5. Sensitive Incident Reporting (Domestic Violence & Child Abuse)
- [x] **Calm & Sensitive UI Tone:** Confidential & protected reporting header.
- [x] **Anonymous Toggle:** Option to submit report without revealing personal credentials.
- [x] **Evidence Uploader:** Photo/Video attachment selector.
- [x] **Agency Selector:** Auto-detection of nearest police/social service station.

### 6. Live Record & Send Screen
- [x] **Camera Preview Interface:** Camera overlay with stealth mode toggle (darkens screen).
- [x] **One-Tap Send:** Instant upload mechanism with real-time progress bar to Control Center.

### 7. Alerts & AI CCTV Simulator (Hackathon Demo Center)
- [x] **AI CCTV Feed Overlay:** Bounding boxes for Weapons, Fights, and License Plates.
- [x] **Hackathon Threat Triggers:** Interactive demo buttons allowing judges to simulate live AI threat flags.
- [x] **Chronological Feed:** Real-time agency response log feed.

### 8. Profile & Settings
- [x] **User & Contact Management:** User credentials, protected citizen ID badge, and linked emergency agencies.
- [x] **Preferences:** Language switcher (Nepali / English) and notification toggles.

---

## Phase 4: Flutter Motion & Transitions (Replacing GSAP)
- [x] **Custom Route Transitions:** Implemented `CustomPageRoute` combining `SlideTransition` + `FadeTransition` (`Curves.easeInOutCubic`, 350ms).
- [x] **SOS Pulse Animation:** Continuous radial glow using `AnimationController` (`repeat` + `reverse`).
- [ ] **Hero Animations:** Shared element transitions when expanding dashboard cards into detail screens.
- [ ] **Staggered Entrance Animations:** List item fade-up entrance for the Alerts Feed using `flutter_animate`.

---

## Phase 5: Backend & AI CCTV Pipeline Integration
- [ ] **CCTV Alert Webhook/Firestore Integration:** Listen to real-time CCTV AI detections (weapon/fight/plate detection) via Firestore streams.
- [ ] **Push Notification Engine:** Send high-priority Firebase Cloud Messaging (FCM) notifications to police, hospital, and agency dashboards.
