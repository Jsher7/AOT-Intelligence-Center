import type { Lang } from '../context/AppContext'

export const t: Record<Lang, {
  appTitle: string
  appSubtitle: string
  welcomeTitle: string
  welcomeBody: string
  topics: string[]
  placeholder: string
  placeholderRecording: string
  send: string
  clearChat: string
  attachFile: string
  recordVoice: string
  helpHint: string
  errorPrefix: string
  micDenied: string
  fileInvalid: string
  fileTooLarge: string
  switchedTo: string
}> = {
  en: {
    appTitle: 'AOT Intelligence Center',
    appSubtitle: 'Ask anything about AOT',
    welcomeTitle: 'Welcome to AOT Intelligence Center',
    welcomeBody: 'I can help you with questions about:',
    topics: ['Admissions', 'Placements', 'Academics', 'Faculty', 'Campus Life', 'Courses'],
    placeholder: 'Ask anything about AOT...',
    placeholderRecording: 'Listening...',
    send: 'Send',
    clearChat: 'Clear chat',
    attachFile: 'Attach file',
    recordVoice: 'Record voice',
    helpHint: 'Press Enter to send • Shift+Enter for new line',
    errorPrefix: 'Sorry, I encountered an error:',
    micDenied: 'Microphone access denied.',
    fileInvalid: 'Invalid file type. Please upload an image, PDF, or DOCX.',
    fileTooLarge: 'File too large. Maximum size is 20MB.',
    switchedTo: 'Switched to English. New replies will be in English.',
  },
  hi: {
    appTitle: 'AOT इंटेलिजेंस सेंटर',
    appSubtitle: 'AOT के बारे में कुछ भी पूछें',
    welcomeTitle: 'AOT इंटेलिजेंस सेंटर में आपका स्वागत है',
    welcomeBody: 'मैं इन विषयों पर आपकी सहायता कर सकता हूँ:',
    topics: ['प्रवेश', 'प्लेसमेंट', 'शिक्षा', 'फैकल्टी', 'कैम्पस जीवन', 'कोर्स'],
    placeholder: 'AOT के बारे में कुछ भी पूछें...',
    placeholderRecording: 'सुन रहा हूँ...',
    send: 'भेजें',
    clearChat: 'चैट साफ़ करें',
    attachFile: 'फ़ाइल जोड़ें',
    recordVoice: 'आवाज़ रिकॉर्ड करें',
    helpHint: 'भेजने के लिए Enter • नई लाइन के लिए Shift+Enter',
    errorPrefix: 'क्षमा करें, एक त्रुटि हुई:',
    micDenied: 'माइक्रोफ़ोन की अनुमति नहीं मिली।',
    fileInvalid: 'अमान्य फ़ाइल प्रकार। कृपया image, PDF, या DOCX अपलोड करें।',
    fileTooLarge: 'फ़ाइल बहुत बड़ी है। अधिकतम आकार 20MB है।',
    switchedTo: 'भाषा हिंदी में बदली गई। अब उत्तर हिंदी में मिलेंगे।',
  },
  bn: {
    appTitle: 'AOT ইন্টেলিজেন্স সেন্টার',
    appSubtitle: 'AOT সম্পর্কে যেকোনো প্রশ্ন করুন',
    welcomeTitle: 'AOT ইন্টেলিজেন্স সেন্টারে স্বাগতম',
    welcomeBody: 'আমি এই বিষয়গুলিতে সাহায্য করতে পারি:',
    topics: ['ভর্তি', 'প্লেসমেন্ট', 'শিক্ষা', 'অধ্যাপক', 'ক্যাম্পাস জীবন', 'কোর্স'],
    placeholder: 'AOT সম্পর্কে যেকোনো প্রশ্ন করুন...',
    placeholderRecording: 'শুনছি...',
    send: 'পাঠান',
    clearChat: 'চ্যাট মুছুন',
    attachFile: 'ফাইল সংযুক্ত করুন',
    recordVoice: 'ভয়েস রেকর্ড করুন',
    helpHint: 'পাঠাতে Enter • নতুন লাইনের জন্য Shift+Enter',
    errorPrefix: 'দুঃখিত, একটি ত্রুটি ঘটেছে:',
    micDenied: 'মাইক্রোফোন অনুমতি প্রত্যাখ্যাত।',
    fileInvalid: 'অবৈধ ফাইল প্রকার। অনুগ্রহ করে image, PDF, বা DOCX আপলোড করুন।',
    fileTooLarge: 'ফাইল অনেক বড়। সর্বোচ্চ আকার 20MB।',
    switchedTo: 'ভাষা বাংলায় পরিবর্তিত। এখন থেকে উত্তর বাংলায় হবে।',
  },
}
