import SwiftUI
import UIKit

struct ImagePickerSheet: UIViewControllerRepresentable {
    var sourceType: UIImagePickerController.SourceType
    var ghostImage: UIImage?
    var onImagePicked: (UIImage) -> Void
    @Environment(\.dismiss) private var dismiss

    func makeCoordinator() -> Coordinator {
        Coordinator(self)
    }

    func makeUIViewController(context: Context) -> UIImagePickerController {
        let picker = UIImagePickerController()
        if sourceType == .camera && UIImagePickerController.isSourceTypeAvailable(.camera) {
            picker.sourceType = .camera
            if let ghostImage {
                let overlay = UIImageView(image: ghostImage)
                overlay.contentMode = .scaleAspectFit
                overlay.alpha = 0.32
                overlay.isUserInteractionEnabled = false
                overlay.frame = UIScreen.main.bounds
                picker.cameraOverlayView = overlay
            }
        } else {
            picker.sourceType = .photoLibrary
        }
        picker.delegate = context.coordinator
        return picker
    }

    func updateUIViewController(_ uiViewController: UIImagePickerController, context: Context) {}

    final class Coordinator: NSObject, UIImagePickerControllerDelegate, UINavigationControllerDelegate {
        let parent: ImagePickerSheet
        init(_ parent: ImagePickerSheet) { self.parent = parent }

        func imagePickerController(_ picker: UIImagePickerController, didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey: Any]) {
            if let image = info[.originalImage] as? UIImage {
                parent.onImagePicked(image)
            }
            parent.dismiss()
        }

        func imagePickerControllerDidCancel(_ picker: UIImagePickerController) {
            parent.dismiss()
        }
    }
}

struct PinnableMacroPhotoView: View {
    let image: UIImage
    let pins: [PhotoPin]
    var editable: Bool = true
    var onAddPin: ((Double, Double) -> Void)?
    var onRemoveLastPin: (() -> Void)?

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            GeometryReader { geo in
                ZStack {
                    Image(uiImage: image)
                        .resizable()
                        .scaledToFill()
                        .frame(width: geo.size.width, height: geo.size.height)
                        .clipped()
                        .contentShape(Rectangle())
                        .onTapGesture { location in
                            guard editable, let onAddPin else { return }
                            let nx = min(max(Double(location.x / geo.size.width), 0.04), 0.96)
                            let ny = min(max(Double(location.y / geo.size.height), 0.04), 0.96)
                            HapticsManager.shared.detent(intensity: 0.6, sharpness: 0.9)
                            onAddPin(nx, ny)
                        }

                    ForEach(pins) { pin in
                        ZStack {
                            Circle()
                                .fill(BenchTheme.brass)
                                .frame(width: 24, height: 24)
                                .shadow(color: .black.opacity(0.6), radius: 3)
                            Circle()
                                .stroke(BenchTheme.obsidian, lineWidth: 1.5)
                                .frame(width: 24, height: 24)
                            Text("\(pin.number)")
                                .font(BenchTheme.monoSpec(11, weight: .bold))
                                .foregroundStyle(BenchTheme.onAccent)
                        }
                        .position(
                            x: geo.size.width * pin.normalizedX,
                            y: geo.size.height * pin.normalizedY
                        )
                    }
                }
            }
            .frame(height: 210)
            .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
            .overlay(
                RoundedRectangle(cornerRadius: 14, style: .continuous)
                    .stroke(BenchTheme.brass.opacity(0.35), lineWidth: 0.9)
            )

            if editable {
                HStack {
                    Label("Tap photo to drop numbered screw pins", systemImage: "mappin.and.ellipse")
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                    Spacer()
                    if !pins.isEmpty, let onRemoveLastPin {
                        Button("Undo Pin", action: onRemoveLastPin)
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(BenchTheme.brass)
                    }
                }
            }
        }
    }
}
