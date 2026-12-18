# Privacy Policy — TikCam

**Last updated:** December 14, 2026

TikCam ("we", "the app") is a camera application that applies photographic filters to photos and videos. Your privacy is designed into the app: the core camera and filters work entirely on your device, and we do not operate accounts or collect personal data. An optional, toggleable cloud feature can design filters with an AI model and is clearly disclosed below.

## 1. Data We Collect

See section 4 for optional transfers to the model provider. TikCam has no account system, no sign-up, no analytics SDKs, no advertising identifiers, and no crash-reporting services that identify you.

## 2. Camera, Microphone and Photos

- **Camera:** Used only to show the live preview and to capture the photos and videos you choose to take. Frames are processed on your device to apply filters. The full-resolution photo or video is not transmitted for matching; only when the cloud AI filter feature is enabled (see section 4) is a small, low-resolution thumbnail sent to the model provider to design a filter.
- **Microphone:** Used only to record audio while you capture a video. Video mode may request microphone access before recording starts.
- **Photo Library:** Used only when you tap Save (to store a captured photo or video into your Photos library) or when you share a photo. The app does not read or scan your existing photo library.

These permissions are requested at the moment of use and are controlled by iOS Settings.

## 3. On-Device Processing

All built-in filters, scene detection and photo editing run locally on your device. The photos and videos you capture stay on your device until you choose to save or share them.

## 4. Cloud AI Filters

By default the camera uses local color measurements and, when available, Apple Vision on iOS for scene labels and face detection. Face detection helps choose portrait colors. The app does not identify individuals or store face templates.

Cloud matching is off by default. When you choose to enable it for this session, Auto mode sends JPEG previews (up to 320 pixels on the longest edge) over HTTPS to Volcengine Ark to generate and rank custom color adjustments. A preview may contain faces or other personal details. It is sent when matching starts or the scene changes, at most once per 12 seconds by default. Optional Fast matching allows a preview up to once every 3 seconds as the scene changes or you browse styles, including after manual selection. Requests for more styles also include numeric filter settings from the previous recommendations. The provider handles these requests under its own data terms. The full photo, video and microphone audio are not sent for matching.

You can turn matching off in Settings to stop new requests. A pending request may already have reached the provider. The developer test key stays in memory for the session and is cleared on switch-off or relaunch. The connection test sends a bundled landscape thumbnail, not a live frame. Provider charges may apply.

## 5. Sharing and Saving

When you tap Share or Save, the action is performed by iOS system services (the share sheet or the Photos library). We do not transmit your media anywhere else.

## 6. Children

Keep cloud matching off for children. The app contains no age-restricted content and no advertising.

## 7. Your Rights and Controls

- You can revoke camera, microphone or photo access at any time in iOS Settings → Privacy & Security.
- You can turn off **Vision Model Filters** in the app's Settings at any time to run fully offline; you can also clear or replace any API key you entered there.
- The in-app gallery holds recent captures in memory. Copies saved to Photos can be deleted in Photos.

## 8. Changes to This Policy

If this policy changes, the updated version will be published at this same address with a new "last updated" date.

## 9. Contact

Questions about this policy: please contact the developer via the support link on the App Store listing.
