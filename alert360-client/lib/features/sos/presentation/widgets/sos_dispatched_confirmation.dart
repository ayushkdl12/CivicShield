import 'package:flutter/material.dart';

class SosDispatchedConfirmation extends StatelessWidget {
  const SosDispatchedConfirmation({
    super.key,
    required this.latitude,
    required this.longitude,
    required this.onReset,
  });

  final String latitude;
  final String longitude;
  final VoidCallback onReset;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        color: Colors.green.shade50,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Colors.green.shade300),
      ),
      child: Column(
        children: [
          const Icon(Icons.check_circle_rounded, color: Colors.green, size: 64),
          const SizedBox(height: 16),
          const Text(
            'EMERGENCY ALERT DISPATCHED',
            textAlign: TextAlign.center,
            style: TextStyle(
              color: Color(0xFF111827),
              fontSize: 18,
              fontWeight: FontWeight.w900,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'Coordinates ($latitude, $longitude) recorded to Emergency Control Database.',
            textAlign: TextAlign.center,
            style: const TextStyle(color: Color(0xFF4B5563), fontSize: 12),
          ),
          const SizedBox(height: 20),
          ElevatedButton(
            onPressed: onReset,
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xFF111827),
              foregroundColor: Colors.white,
            ),
            child: const Text('Reset SOS Button'),
          ),
        ],
      ),
    );
  }
}
