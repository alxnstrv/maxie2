import { useState } from 'react';
import { Link, Paperclip, Eraser } from 'lucide-react';
import svgPaths from "./imports/svg-fvxzxdt1bg";

function LogoHeader() {
  return (
    <div className="absolute h-[83px] left-1/2 top-0 translate-x-[-50%] w-full max-w-[600px] px-4">
      <svg className="block size-full" fill="none" preserveAspectRatio="none" viewBox="0 0 600 83">
        <g id="Frame 3577">
          <g id="Vector">
            <path d={svgPaths.p136d3a00} fill="white" />
            <path d={svgPaths.p23715200} fill="white" />
            <path d={svgPaths.p338c0880} fill="white" />
            <path d={svgPaths.pe95cd00} fill="white" />
            <path d={svgPaths.p1b0d800} fill="white" />
            <path d={svgPaths.p3837fd80} fill="white" />
            <path d={svgPaths.p14f9ae00} fill="white" />
            <path d={svgPaths.p2372baf0} fill="white" />
            <path d={svgPaths.pd93c8f0} fill="white" />
            <path d={svgPaths.pa127f00} fill="white" />
          </g>
        </g>
      </svg>
    </div>
  );
}

function FormattingToolbar() {
  const [activeFormats, setActiveFormats] = useState<string[]>([]);

  const toggleFormat = (format: string) => {
    setActiveFormats(prev => 
      prev.includes(format) 
        ? prev.filter(f => f !== format)
        : [...prev, format]
    );
  };

  return (
    <div className="bg-[#F3EDFF] h-12 rounded-[24px] flex items-center justify-center gap-3 px-4 w-full max-w-[228px]">
      {/* Bold Button */}
      <button 
        onClick={() => toggleFormat('bold')}
        className={`w-5 h-5 flex items-center justify-center text-[16px] font-bold text-[#212121] rounded transition-colors ${
          activeFormats.includes('bold') ? 'bg-white' : 'hover:bg-white/50'
        }`}
      >
        B
      </button>
      
      {/* Italic Button */}
      <button 
        onClick={() => toggleFormat('italic')}
        className={`w-5 h-5 flex items-center justify-center text-[16px] italic text-[#212121] rounded transition-colors ${
          activeFormats.includes('italic') ? 'bg-white' : 'hover:bg-white/50'
        }`}
      >
        I
      </button>
      
      {/* Underline Button */}
      <button 
        onClick={() => toggleFormat('underline')}
        className={`w-5 h-5 flex items-center justify-center text-[16px] underline text-[#212121] rounded transition-colors ${
          activeFormats.includes('underline') ? 'bg-white' : 'hover:bg-white/50'
        }`}
      >
        U
      </button>
      
      {/* Strikethrough Button */}
      <button 
        onClick={() => toggleFormat('strikethrough')}
        className={`w-5 h-5 flex items-center justify-center text-[16px] line-through text-[#212121] rounded transition-colors ${
          activeFormats.includes('strikethrough') ? 'bg-white' : 'hover:bg-white/50'
        }`}
      >
        S
      </button>
      
      {/* Divider */}
      <div className="w-px h-5 bg-[#D7D0E7]" />
      
      {/* Link Button */}
      <button 
        onClick={() => toggleFormat('link')}
        className={`w-5 h-5 flex items-center justify-center text-[#212121] rounded transition-colors ${
          activeFormats.includes('link') ? 'bg-white' : 'hover:bg-white/50'
        }`}
      >
        <Link size={16} />
      </button>
      
      {/* Attachment Button */}
      <button 
        onClick={() => toggleFormat('attachment')}
        className={`w-5 h-5 flex items-center justify-center text-[#212121] rounded transition-colors ${
          activeFormats.includes('attachment') ? 'bg-white' : 'hover:bg-white/50'
        }`}
      >
        <Paperclip size={16} />
      </button>
    </div>
  );
}

function EraseButton() {
  const handleErase = () => {
    console.log('Erase formatting');
  };

  return (
    <button 
      className="bg-[#f3edff] p-3 rounded-full hover:bg-[#e6d9ff] transition-colors flex items-center justify-center"
      onClick={handleErase}
      title="Очистить форматирование"
    >
      <Eraser size={16} className="text-[#212121]" />
    </button>
  );
}

export default function App() {
  const [title, setTitle] = useState('');
  const [message, setMessage] = useState('');
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    console.log('Submitting:', { title, message, files: selectedFiles });
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setSelectedFiles(Array.from(e.target.files));
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-[#6528d7] to-white relative overflow-x-hidden">
      <LogoHeader />
      
      <div className="flex items-center justify-center min-h-screen px-4 pt-20 pb-8">
        <div className="bg-white rounded-[34px] p-4 sm:p-6 lg:p-8 w-full max-w-[599px] shadow-lg">
          <h1 className="text-2xl sm:text-3xl lg:text-4xl font-medium mb-6 text-black">
            Рассылка Maxie
          </h1>
          
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Title Input */}
            <div className="bg-white h-14 rounded-[20px] border border-[#e7e7e7] relative">
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Введите заголовок (необязательно)"
                className="w-full h-full px-5 bg-transparent rounded-[20px] text-[16px] text-[#625f6c] placeholder:text-[#625f6c] border-none outline-none"
              />
            </div>

            {/* Message Input */}
            <div className="bg-white min-h-[200px] rounded-[20px] border border-[#e7e7e7] relative">
              <div className="p-5 h-full">
                <textarea
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  placeholder="Введите текст сообщения"
                  className="w-full h-32 sm:h-40 bg-transparent text-[16px] text-[#625f6c] placeholder:text-[#625f6c] border-none outline-none resize-none"
                />
                
                <div className="flex items-center justify-between mt-4 flex-wrap gap-4">
                  <FormattingToolbar />
                  <EraseButton />
                </div>
              </div>
            </div>

            {/* File Upload */}
            <div className="bg-white h-[70px] rounded-[20px] border border-[#e7e7e7] relative">
              <label className="flex items-center h-full px-5 gap-2.5 cursor-pointer hover:bg-gray-50 transition-colors">
                <div className="relative shrink-0 size-6 flex items-center justify-center">
                  <Paperclip size={20} className="text-[#878787]" />
                </div>
                <div className="flex-1">
                  <div className="text-[16px] text-[#625f6c]">
                    {selectedFiles.length > 0 
                      ? `Выбрано файлов: ${selectedFiles.length}` 
                      : "Нажмите чтобы добавить файл"
                    }
                  </div>
                  <div className="text-[12px] text-[#878787] leading-normal">
                    Поддерживаются: JPG, PNG, GIF, MP4, MOV
                  </div>
                </div>
                <input 
                  type="file" 
                  accept=".jpg,.jpeg,.png,.gif,.mp4,.mov" 
                  multiple 
                  onChange={handleFileChange}
                  className="hidden" 
                />
              </label>
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              className="bg-[#5e2ccf] w-full h-16 sm:h-20 lg:h-24 rounded-full text-white text-lg sm:text-xl font-normal hover:bg-[#4e1fb5] transition-colors"
            >
              Опубликовать пост
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}