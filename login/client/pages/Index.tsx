import { useState } from "react";

export default function Index() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    // Handle login logic here
    console.log("Login attempt:", { email, password });
  };

  return (
    <div
      className="min-h-screen flex items-center justify-center p-4"
      style={{
        backgroundImage: 'url(https://cdn.builder.io/api/v1/image/assets%2Fac748082b58c4554b419412842477adc%2F5a237cc88e75486e850c25b29da250d7?format=webp&width=800)',
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        backgroundRepeat: 'no-repeat'
      }}
    >
      <div className="w-full max-w-[400px] bg-white rounded-[34px] p-6">
        {/* Logo Section */}
        <div className="flex items-center gap-2.5 mb-6">
          <img
            src="/maxilish-logo.svg"
            alt="Maxilish edu"
            className="h-8 w-auto"
          />
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-3">
          {/* Email Input */}
          <div className="bg-[#F6F7F8] rounded-[20px] px-5 py-[18px]">
            <input
              type="text"
              placeholder="Электронная почта или логин"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full bg-transparent text-black font-geologica text-sm font-normal leading-5 placeholder:text-black outline-none"
            />
          </div>

          {/* Password Input */}
          <div className="bg-[#F6F7F8] rounded-[20px] px-5 py-[18px]">
            <input
              type="password"
              placeholder="Пароль"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full bg-transparent text-black font-geologica text-sm font-normal leading-5 placeholder:text-black outline-none"
            />
          </div>

          {/* Login Button */}
          <button
            type="submit"
            className="w-full bg-[#131416] rounded-[16px] py-[18px] px-[112px] text-white font-geologica text-sm font-normal leading-5 hover:bg-[#1a1c1e] transition-colors"
          >
            Войти в систему
          </button>
        </form>
      </div>
    </div>
  );
}
