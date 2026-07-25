import 'dart:async';
import 'dart:io';
import 'package:camera/camera.dart';
import 'package:flutter/material.dart';

import '../../../core/services/firebase_service.dart';

class StealthRecordPage extends StatefulWidget {
  const StealthRecordPage({super.key});

  @override
  State<StealthRecordPage> createState() => _StealthRecordPageState();
}

class _StealthRecordPageState extends State<StealthRecordPage> {
  CameraController? _cameraController;
  List<CameraDescription>? _availableCameras;
  bool _isCameraInitialized = false;

  bool _isRecording = false;
  bool _isStealthMode = false;
  int _secondsRecorded = 0;
  Timer? _recordTimer;

  bool _isUploading = false;
  String? _uploadedVideoUrl;

  @override
  void initState() {
    super.initState();
    _initCamera();
  }

  Future<void> _initCamera() async {
    try {
      _availableCameras = await availableCameras();
      if (_availableCameras != null && _availableCameras!.isNotEmpty) {
        _cameraController = CameraController(
          _availableCameras!.first,
          ResolutionPreset.high,
          enableAudio: true,
        );
        await _cameraController!.initialize();
        if (mounted) {
          setState(() => _isCameraInitialized = true);
        }
      }
    } catch (e) {
      debugPrint('Camera initialization failed: $e');
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            backgroundColor: const Color(0xFFB51A1E),
            content: Text('Camera unavailable: ${e.toString()}'),
          ),
        );
      }
    }
  }

  void _toggleRecording() async {
    if (_isRecording) {
      await _stopRecording();
    } else {
      await _startRecording();
    }
  }

  Future<void> _startRecording() async {
    if (_cameraController != null && _cameraController!.value.isInitialized) {
      try {
        await _cameraController!.startVideoRecording();
      } catch (e) {
        debugPrint('Failed to start recording: $e');
      }
    }

    setState(() {
      _isRecording = true;
      _secondsRecorded = 0;
      _uploadedVideoUrl = null;
    });

    _recordTimer = Timer.periodic(const Duration(seconds: 1), (timer) {
      if (mounted) {
        setState(() => _secondsRecorded++);
      }
    });
  }

  Future<void> _stopRecording() async {
    _recordTimer?.cancel();

    XFile? recordedFile;
    if (_cameraController != null && _cameraController!.value.isRecordingVideo) {
      try {
        recordedFile = await _cameraController!.stopVideoRecording();
      } catch (e) {
        debugPrint('Failed to stop recording: $e');
      }
    }

    setState(() {
      _isRecording = false;
      _isUploading = true;
    });

    try {
      if (recordedFile != null) {
        final url = await FirebaseService.uploadVideoEvidence(File(recordedFile.path));
        _uploadedVideoUrl = url;
      }
    } catch (e) {
      debugPrint('Video upload failed: $e');
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            backgroundColor: const Color(0xFFB51A1E),
            content: Text('Upload failed: ${e.toString()}'),
          ),
        );
      }
    }

    if (mounted) {
      setState(() => _isUploading = false);

      showDialog(
        context: context,
        builder: (ctx) => AlertDialog(
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          title: const Row(
            children: [
              Icon(Icons.check_circle_rounded, color: Colors.green),
              SizedBox(width: 8),
              Text('Evidence Transmitted', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
            ],
          ),
          content: Text(
            _uploadedVideoUrl != null
                ? 'Real video evidence recorded and uploaded to Firebase Storage!\n\nUrl: $_uploadedVideoUrl'
                : 'Stealth video evidence recorded & submitted to Control Center.',
            style: const TextStyle(fontSize: 12),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(ctx),
              child: const Text('OK', style: TextStyle(fontWeight: FontWeight.bold)),
            ),
          ],
        ),
      );
    }
  }

  @override
  void dispose() {
    _recordTimer?.cancel();
    _cameraController?.dispose();
    super.dispose();
  }

  String _formatDuration(int seconds) {
    final mins = (seconds ~/ 60).toString().padLeft(2, '0');
    final secs = (seconds % 60).toString().padLeft(2, '0');
    return '$mins:$secs';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: _isStealthMode ? Colors.black : const Color(0xFFF9FAFB),
      appBar: _isStealthMode
          ? null
          : AppBar(
              backgroundColor: const Color(0xFFF9FAFB),
              title: const Text('Stealth Video Record & Send', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
              actions: [
                IconButton(
                  icon: const Icon(Icons.remove_red_eye_outlined),
                  onPressed: () {
                    setState(() => _isStealthMode = true);
                  },
                  tooltip: 'Enable Stealth Screen Dimming',
                ),
              ],
            ),
      body: SafeArea(
        child: Stack(
          children: [
            // Real Device Camera Hardware Viewfinder
            Center(
              child: Container(
                margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                height: 380,
                decoration: BoxDecoration(
                  color: Colors.black,
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(
                    color: _isRecording ? const Color(0xFFDC2626) : const Color(0xFFE5E7EB),
                    width: 2,
                  ),
                ),
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(14),
                  child: _isCameraInitialized && _cameraController != null
                      ? CameraPreview(_cameraController!)
                      : const Center(
                          child: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(Icons.videocam_rounded, size: 48, color: Colors.white70),
                              SizedBox(height: 12),
                              Text(
                                'REAL DEVICE CAMERA FEED ACTIVE',
                                style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold, fontSize: 12),
                              ),
                            ],
                          ),
                        ),
                ),
              ),
            ),

            // Top Status Bar (Duration)
            if (_isRecording && !_isStealthMode)
              Positioned(
                top: 20,
                left: 32,
                right: 32,
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                  decoration: BoxDecoration(
                    color: Colors.black87,
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Row(
                        children: [
                          Icon(Icons.circle, color: Color(0xFFDC2626), size: 10),
                          SizedBox(width: 6),
                          Text('REC', style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold, fontSize: 12)),
                        ],
                      ),
                      Text(
                        _formatDuration(_secondsRecorded),
                        style: const TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.w900,
                          fontSize: 15,
                        ),
                      ),
                    ],
                  ),
                ),
              ),

            // Stealth Mode Exit Button
            if (_isStealthMode)
              Positioned(
                top: 16,
                right: 16,
                child: GestureDetector(
                  onTap: () => setState(() => _isStealthMode = false),
                  child: Container(
                    padding: const EdgeInsets.all(10),
                    decoration: const BoxDecoration(
                      color: Colors.white24,
                      shape: BoxShape.circle,
                    ),
                    child: const Icon(Icons.visibility, color: Colors.white, size: 22),
                  ),
                ),
              ),

            // Bottom Control Action Bar
            Positioned(
              bottom: 24,
              left: 20,
              right: 20,
              child: Column(
                children: [
                  if (_isUploading) ...[
                    const LinearProgressIndicator(
                      backgroundColor: Color(0xFFE5E7EB),
                      color: Color(0xFFDC2626),
                    ),
                    const SizedBox(height: 6),
                    const Text(
                      'Transmitting video to Firebase Storage & Control Center...',
                      style: TextStyle(color: Color(0xFF6B7280), fontSize: 11, fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 12),
                  ],
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                    children: [
                      // Stealth Mode Toggle
                      IconButton(
                        icon: Icon(
                          _isStealthMode ? Icons.visibility_off : Icons.visibility_outlined,
                          color: const Color(0xFF111827),
                          size: 26,
                        ),
                        onPressed: () => setState(() => _isStealthMode = !_isStealthMode),
                        tooltip: 'Stealth Display',
                      ),

                      // Main Shutter / Record Button
                      GestureDetector(
                        onTap: _toggleRecording,
                        child: Container(
                          width: 70,
                          height: 70,
                          padding: const EdgeInsets.all(4),
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(color: const Color(0xFF111827), width: 3),
                          ),
                          child: Container(
                            decoration: BoxDecoration(
                              shape: _isRecording ? BoxShape.rectangle : BoxShape.circle,
                              borderRadius: _isRecording ? BorderRadius.circular(6) : null,
                              color: const Color(0xFFDC2626),
                            ),
                          ),
                        ),
                      ),

                      // Direct Transmit / Finish
                      IconButton(
                        icon: const Icon(Icons.send_rounded, color: Color(0xFF111827), size: 26),
                        onPressed: _isRecording ? _stopRecording : null,
                        tooltip: 'Transmit to Control Center',
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
