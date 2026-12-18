
import Vision

// Registered on the local Capacitor bridge. No image storage or network access.
@objc(TikCamBridgeController)
final class TikCamBridgeController: CAPBridgeViewController {
    override func capacitorDidLoad() {
        super.capacitorDidLoad()
        bridge?.registerPluginInstance(SceneVision())
    }
}

@objc(SceneVision)
final class SceneVision: CAPPlugin, CAPBridgedPlugin {
    let identifier = "SceneVision"
    let jsName = "SceneVision"
    let pluginMethods = [CAPPluginMethod(name: "classify", returnType: CAPPluginReturnPromise)]
    private let queue = DispatchQueue(label: "com.aicam.scene", qos: .utility)

    @objc func classify(_ call: CAPPluginCall) {
        guard let jpg = call.getString("jpeg"), jpg.count < 250000,
              let data = Data(base64Encoded: jpg) else {
            call.reject("Invalid thumbnail")
            return
        }
        queue.async {
            let faces = VNDetectFaceRectanglesRequest()
            let objects = VNClassifyImageRequest()
            do {
                try VNImageRequestHandler(data: data, options: [:]).perform([faces, objects])
                let portrait = (faces.results ?? []).contains {
                    $0.confidence > 0.65 && $0.boundingBox.width >= 0.11
                }
                let labels = (objects.results ?? []).prefix(12)
                    .filter { $0.confidence > 0.32 }.map { $0.identifier.lowercased() }
                let food: Set<String> = ["food","meal","dessert","fruit","pizza","sushi","bread","pasta","cake","coffee","salad","vegetable","seafood"]
                let outdoor: Set<String> = ["mountain","ocean","beach","forest","waterfall","lake","landscape","sunset","sky","nature"]
                var scene = ""
                if portrait { scene = "portrait" }
                else if !food.isDisjoint(with: labels) { scene = "food" }
                else if !outdoor.isDisjoint(with: labels) { scene = "landscape" }
                call.resolve(["scene": scene])
            } catch {
                call.reject("Vision unavailable")
            }
        }
    }
}
