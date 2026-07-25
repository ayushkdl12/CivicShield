import 'dart:io';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_storage/firebase_storage.dart';

class FirebaseService {
  static final FirebaseFirestore _firestore = FirebaseFirestore.instance;
  static final FirebaseStorage _storage = FirebaseStorage.instance;

  // Submit Real Incident Report
  static Future<String> submitIncidentReport({
    required String category,
    required String location,
    required String description,
    required bool isAnonymous,
    required String userId,
    List<File> evidenceFiles = const [],
  }) async {
    List<String> fileUrls = [];

    // Upload evidence files if present
    for (int i = 0; i < evidenceFiles.length; i++) {
      final file = evidenceFiles[i];
      final fileName = 'incidents/${DateTime.now().millisecondsSinceEpoch}_$i.jpg';
      final ref = _storage.ref().child(fileName);
      final uploadTask = await ref.putFile(file);
      final downloadUrl = await uploadTask.ref.getDownloadURL();
      fileUrls.add(downloadUrl);
    }

    final docRef = await _firestore.collection('incidents').add({
      'category': category,
      'location': location,
      'description': description,
      'isAnonymous': isAnonymous,
      'userId': isAnonymous ? 'ANONYMOUS' : userId,
      'evidenceUrls': fileUrls,
      'status': 'PENDING_REVIEW',
      'createdAt': FieldValue.serverTimestamp(),
    });

    return docRef.id;
  }

  // Dispatch Real Emergency SOS Alert
  static Future<String> dispatchSOSAlert({
    required double latitude,
    required double longitude,
    required String userId,
    required String userEmail,
  }) async {
    final docRef = await _firestore.collection('sos_alerts').add({
      'userId': userId,
      'userEmail': userEmail,
      'latitude': latitude,
      'longitude': longitude,
      'status': 'DISPATCHED_TO_POLICE_AND_AMBULANCE',
      'createdAt': FieldValue.serverTimestamp(),
    });

    return docRef.id;
  }

  // Upload Real Video Evidence File to Firebase Storage
  static Future<String> uploadVideoEvidence(File videoFile) async {
    final fileName = 'video_evidence/REC_${DateTime.now().millisecondsSinceEpoch}.mp4';
    final ref = _storage.ref().child(fileName);
    final uploadTask = await ref.putFile(videoFile);
    final downloadUrl = await uploadTask.ref.getDownloadURL();

    await _firestore.collection('stealth_recordings').add({
      'videoUrl': downloadUrl,
      'createdAt': FieldValue.serverTimestamp(),
      'status': 'TRANSMITTED_TO_CONTROL_ROOM',
    });

    return downloadUrl;
  }

  // Stream Real CCTV Threat Feeds from Firestore
  static Stream<QuerySnapshot> getCctvThreatsStream() {
    return _firestore
        .collection('cctv_threats')
        .orderBy('createdAt', descending: true)
        .snapshots();
  }
}
