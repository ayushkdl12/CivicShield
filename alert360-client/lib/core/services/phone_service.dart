import 'package:url_launcher/url_launcher.dart';

class PhoneService {
  static Future<bool> makePhoneCall(String phoneNumber) async {
    final Uri launchUri = Uri(
      scheme: 'tel',
      path: phoneNumber.replaceAll(' ', ''),
    );
    if (await canLaunchUrl(launchUri)) {
      return await launchUrl(launchUri);
    } else {
      return false;
    }
  }
}
