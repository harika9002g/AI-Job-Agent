import Link from "next/link";

export default function Home() {
  return (
    <div className="text-center py-20">
      <h1 className="text-4xl font-bold mb-4">AI Job Auto Apply</h1>
      <p className="text-gray-500 mb-8 max-w-lg mx-auto">
        Upload your resume, add job URLs, and let AI tailor and submit your applications.
      </p>
      <div className="flex gap-4 justify-center">
        <Link
          href="/profile"
          className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 font-medium"
        >
          Set Up Profile
        </Link>
        <Link
          href="/jobs"
          className="border border-gray-300 px-6 py-3 rounded-lg hover:bg-gray-100 font-medium"
        >
          Add Jobs
        </Link>
      </div>
    </div>
  );
}
