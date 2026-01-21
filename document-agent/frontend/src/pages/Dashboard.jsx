import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { documentsAPI } from '../api';
import { 
  Upload, 
  FileText, 
  Search, 
  FileOutput,  // FileCompare 대신 사용
  LogOut 
} from 'lucide-react';
import { useDropzone } from 'react-dropzone';

export default function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState(null);
  const [activeTab, setActiveTab] = useState('upload');

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    try {
      const response = await documentsAPI.list();
      setDocuments(response.data);
    } catch (error) {
      console.error('Failed to fetch documents:', error);
    }
  };

  const onDrop = async (acceptedFiles) => {
    const file = acceptedFiles[0];
    if (!file) return;

    // Check file size (max 10MB)
    const MAX_SIZE = 10 * 1024 * 1024; // 10MB
    if (file.size > MAX_SIZE) {
      alert(`파일 크기가 너무 큽니다. 최대 10MB까지 가능합니다. (현재: ${(file.size / 1024 / 1024).toFixed(2)}MB)`);
      return;
    }

    setLoading(true);
    try {
      await documentsAPI.upload(file);
      await fetchDocuments();
      alert('문서가 성공적으로 업로드되었습니다!');
    } catch (error) {
      console.error('Upload error:', error);
      alert('업로드 실패: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx']
    },
    multiple: false
  });

  const handleSummarize = async (docId) => {
    setLoading(true);
    try {
      const response = await documentsAPI.summarize(docId);
      setResult({ type: 'summary', content: response.data.summary });
      setActiveTab('result');
    } catch (error) {
      alert('요약 실패: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const handleAskQuestion = async () => {
    if (!selectedDoc || !question) return;

    setLoading(true);
    try {
      const response = await documentsAPI.askQuestion(selectedDoc, question);
      setResult({ type: 'answer', content: response.data.answer, question });
      setQuestion('');
      setActiveTab('result');
    } catch (error) {
      alert('질문 처리 실패: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (docId) => {
    if (!confirm('정말 삭제하시겠습니까?')) return;

    try {
      await documentsAPI.delete(docId);
      await fetchDocuments();
    } catch (error) {
      alert('삭제 실패: ' + (error.response?.data?.detail || error.message));
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6 flex justify-between items-center">
          <h1 className="text-3xl font-bold text-gray-900">📄 Document Agent</h1>
          <div className="flex items-center gap-4">
            <span className="text-gray-700">{user?.username}</span>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
            >
              <LogOut size={20} />
              로그아웃
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <FeatureCard
            icon={<Upload />}
            title="문서 업로드"
            description="PDF, DOCX, TXT 파일 업로드"
          />
          <FeatureCard
            icon={<FileText />}
            title="자동 요약"
            description="AI 기반 문서 요약"
          />
          <FeatureCard
            icon={<FileOutput />}
            title="문서 비교"
            description="두 문서 차이 분석"
          />
          <FeatureCard
            icon={<Search />}
            title="질문 응답"
            description="문서 기반 Q&A"
          />
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-2xl font-bold mb-4">내 문서</h2>
          
          {/* Upload Section */}
          <div className="mb-8">
            <h3 className="text-lg font-semibold mb-4">문서 업로드</h3>
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
                isDragActive
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-300 hover:border-blue-400'
              }`}
            >
              <input {...getInputProps()} />
              <Upload className="mx-auto mb-4 text-gray-400" size={40} />
              {isDragActive ? (
                <p className="text-blue-600 font-semibold">문서를 여기에 놓으세요</p>
              ) : (
                <>
                  <p className="text-gray-700 font-semibold">문서를 드래그하거나 클릭하여 업로드</p>
                  <p className="text-gray-500 text-sm">지원 형식: PDF, DOCX, TXT, XLSX</p>
                </>
              )}
              {loading && <p className="text-blue-600 mt-2">업로드 중...</p>}
            </div>
          </div>

          {/* Documents List Section */}
          <div>
            <h3 className="text-lg font-semibold mb-4">업로드된 문서</h3>
            {documents.length === 0 ? (
              <p className="text-gray-500 text-center py-8">
                업로드된 문서가 없습니다
              </p>
            ) : (
              <div className="space-y-4">
                {documents.map((doc) => (
                  <div key={doc.id} className="border p-4 rounded flex justify-between items-center">
                    <div>
                      <p className="font-semibold">{doc.original_filename}</p>
                      <p className="text-sm text-gray-500">{(doc.file_size / 1024).toFixed(2)} KB</p>
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleSummarize(doc.id)}
                        className="px-3 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 text-sm"
                      >
                        요약
                      </button>
                      <button
                        onClick={() => setSelectedDoc(doc.id)}
                        className="px-3 py-2 bg-green-600 text-white rounded hover:bg-green-700 text-sm"
                      >
                        Q&A
                      </button>
                      <button
                        onClick={() => handleDelete(doc.id)}
                        className="px-3 py-2 bg-red-600 text-white rounded hover:bg-red-700 text-sm"
                      >
                        삭제
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Q&A Section */}
        {selectedDoc && (
          <div className="bg-white rounded-lg shadow p-6 mt-8">
            <h3 className="text-lg font-semibold mb-4">문서 질문</h3>
            <div className="flex gap-2">
              <input
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="문서에 대해 질문하세요..."
                className="flex-1 border border-gray-300 rounded px-4 py-2"
                onKeyPress={(e) => e.key === 'Enter' && handleAskQuestion()}
              />
              <button
                onClick={handleAskQuestion}
                disabled={loading}
                className="px-6 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
              >
                {loading ? '처리 중...' : '질문'}
              </button>
            </div>
          </div>
        )}

        {/* Result Section */}
        {result && (
          <div className="bg-white rounded-lg shadow p-6 mt-8">
            <h3 className="text-lg font-semibold mb-4">
              {result.type === 'summary' ? '요약 결과' : '답변'}
            </h3>
            {result.type === 'answer' && (
              <p className="text-gray-600 mb-4"><strong>질문:</strong> {result.question}</p>
            )}
            <p className="text-gray-700 whitespace-pre-wrap">{result.content}</p>
          </div>
        )}
      </main>
    </div>
  );
}

function FeatureCard({ icon, title, description }) {
  return (
    <div className="bg-white p-6 rounded-lg shadow hover:shadow-lg transition-shadow">
      <div className="text-blue-600 mb-4">{icon}</div>
      <h3 className="text-xl font-semibold mb-2">{title}</h3>
      <p className="text-gray-600">{description}</p>
    </div>
  );
}
