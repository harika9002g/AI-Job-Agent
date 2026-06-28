import Link from "next/link";

export default function Nav() {
  return (
    <nav className="bg-white border-b border-gray-200">
      <div className="max-w-5xl mx-auto px-4 flex items-center gap-6 h-14">
        <Link href="/" className="font-bold text-blue-600">
          JobApply AI
        </Link>
        <Link href="/profile" className="text-sm text-gray-600 hover:text-gray-900">
          Profile
        </Link>
        <Link href="/jobs" className="text-sm text-gray-600 hover:text-gray-900">
          Jobs
        </Link>
        <Link href="/applications" className="text-sm text-gray-600 hover:text-gray-900">
          Applications
        </Link>
      </div>
    </nav>
  );
}
