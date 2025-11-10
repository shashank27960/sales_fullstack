import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Card } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { ScrollArea } from '../components/ui/scroll-area';
import { Badge } from '../components/ui/badge';
import { Separator } from '../components/ui/separator';
import { 
  Send, 
  Sparkles, 
  BarChart3, 
  TrendingUp, 
  Package, 
  Users, 
  Star,
  MessageSquare,
  Plus,
  Database,
  Brain,
  Zap
} from 'lucide-react';
import DataVisualization from '../components/DataVisualization';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ChatInterface = () => {
  const [sessions, setSessions] = useState([]);
  const [currentSession, setCurrentSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [stats, setStats] = useState(null);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    loadSessions();
    loadStats();
  }, []);

  useEffect(() => {
    if (currentSession) {
      loadChatHistory(currentSession.session_id);
    }
  }, [currentSession]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadSessions = async () => {
    try {
      const response = await axios.get(`${API}/sessions`);
      setSessions(response.data);
      if (response.data.length === 0) {
        await createNewSession();
      } else {
        setCurrentSession(response.data[0]);
      }
    } catch (error) {
      console.error('Error loading sessions:', error);
    }
  };

  const loadStats = async () => {
    try {
      const response = await axios.get(`${API}/data/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error loading stats:', error);
    }
  };

  const createNewSession = async () => {
    try {
      const response = await axios.post(`${API}/sessions`, {
        session_name: `Analysis Session ${sessions.length + 1}`
      });
      const newSession = response.data;
      setSessions([newSession, ...sessions]);
      setCurrentSession(newSession);
      setMessages([]);
      toast.success('New session created');
    } catch (error) {
      console.error('Error creating session:', error);
      toast.error('Failed to create session');
    }
  };

  const loadChatHistory = async (sessionId) => {
    try {
      const response = await axios.get(`${API}/chat/history/${sessionId}`);
      const history = response.data;
      const formattedMessages = [];
      history.forEach(item => {
        formattedMessages.push({
          role: 'user',
          content: item.user_message,
          timestamp: item.timestamp
        });
        formattedMessages.push({
          role: 'assistant',
          content: item.assistant_response,
          data: item.data,
          timestamp: item.timestamp
        });
      });
      setMessages(formattedMessages);
    } catch (error) {
      console.error('Error loading chat history:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || !currentSession) return;

    const userMessage = {
      role: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await axios.post(`${API}/chat`, {
        session_id: currentSession.session_id,
        message: inputMessage
      });

      const assistantMessage = {
        role: 'assistant',
        content: response.data.response,
        data: response.data.data,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      toast.error('Failed to send message');
      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const StatCard = ({ icon: Icon, label, value, color }) => (
    <Card className="p-4 hover:shadow-lg transition-all duration-300 border-0 bg-white/80 backdrop-blur-sm">
      <div className="flex items-center gap-3">
        <div className={`p-3 rounded-xl ${color}`}>
          <Icon className="h-5 w-5 text-white" />
        </div>
        <div>
          <p className="text-sm text-slate-600 font-medium">{label}</p>
          <p className="text-2xl font-bold text-slate-900">{value}</p>
        </div>
      </div>
    </Card>
  );

  return (
    <div className="min-h-screen p-6" style={{ background: 'linear-gradient(135deg, #f5f7fa 0%, #e8ecf3 100%)' }}>
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <div className="flex items-center gap-3 mb-2">
                <div className="bg-gradient-to-br from-blue-500 to-indigo-600 p-3 rounded-2xl shadow-lg">
                  <Brain className="h-8 w-8 text-white" />
                </div>
                <h1 className="text-5xl font-bold" style={{ fontFamily: 'Space Grotesk, sans-serif', color: '#0f172a' }}>
                  E-commerce Insights AI
                </h1>
              </div>
              <div className="flex items-center gap-4 ml-1">
                <Badge className="bg-blue-100 text-blue-700 hover:bg-blue-100 text-sm px-3 py-1">
                  <Database className="h-3 w-3 mr-1" />
                  Multi-Agent System
                </Badge>
                <Badge className="bg-emerald-100 text-emerald-700 hover:bg-emerald-100 text-sm px-3 py-1">
                  <Zap className="h-3 w-3 mr-1" />
                  Real-time Analysis
                </Badge>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <Button
                data-testid="new-chat-btn"
                onClick={createNewSession}
                className="bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 text-white shadow-lg hover:shadow-xl transition-all duration-300 rounded-full px-6"
              >
                <Plus className="h-5 w-5 mr-2" />
                New Chat
              </Button>
            </div>
          </div>

          {/* Stats Dashboard */}
          {stats && (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
              <StatCard
                icon={Package}
                label="Total Products"
                value={stats.total_products}
                color="bg-gradient-to-br from-blue-500 to-blue-600"
              />
              <StatCard
                icon={BarChart3}
                label="Total Orders"
                value={stats.total_orders}
                color="bg-gradient-to-br from-emerald-500 to-emerald-600"
              />
              <StatCard
                icon={Users}
                label="Customers"
                value={stats.total_customers}
                color="bg-gradient-to-br from-purple-500 to-purple-600"
              />
              <StatCard
                icon={Star}
                label="Reviews"
                value={stats.total_reviews}
                color="bg-gradient-to-br from-amber-500 to-amber-600"
              />
            </div>
          )}
        </div>

        {/* Main Chat Area */}
        <div className="grid grid-cols-12 gap-6">
          {/* Sidebar - Sessions */}
          <div className="col-span-12 lg:col-span-3">
            <Card className="p-4 border-0 bg-white/80 backdrop-blur-sm shadow-xl">
              <h3 className="text-lg font-bold mb-4 flex items-center gap-2 text-slate-900">
                <MessageSquare className="h-5 w-5 text-indigo-600" />
                Chat Sessions
              </h3>
              <Separator className="mb-4" />
              <ScrollArea className="h-[600px]">
                <div className="space-y-2">
                  {sessions.map((session) => (
                    <button
                      key={session.session_id}
                      data-testid={`session-${session.session_id}`}
                      onClick={() => setCurrentSession(session)}
                      className={`w-full text-left p-3 rounded-xl transition-all duration-200 ${
                        currentSession?.session_id === session.session_id
                          ? 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white shadow-lg'
                          : 'bg-slate-100 hover:bg-slate-200 text-slate-700'
                      }`}
                    >
                      <p className="font-semibold truncate">{session.session_name}</p>
                      <p className={`text-xs mt-1 ${
                        currentSession?.session_id === session.session_id
                          ? 'text-blue-100'
                          : 'text-slate-500'
                      }`}>
                        {session.message_count} messages
                      </p>
                    </button>
                  ))}
                </div>
              </ScrollArea>
            </Card>
          </div>

          {/* Chat Messages */}
          <div className="col-span-12 lg:col-span-9">
            <Card className="p-6 border-0 bg-white/80 backdrop-blur-sm shadow-xl">
              <ScrollArea className="h-[600px] pr-4">
                <div className="space-y-4">
                  {messages.length === 0 ? (
                    <div className="flex flex-col items-center justify-center h-full text-center py-20">
                      <div className="bg-gradient-to-br from-blue-100 to-indigo-100 p-6 rounded-full mb-4">
                        <Sparkles className="h-12 w-12 text-indigo-600" />
                      </div>
                      <h3 className="text-2xl font-bold mb-2 text-slate-900">Start Your Analysis</h3>
                      <p className="text-slate-600 max-w-md mb-2">
                        Ask me anything about your e-commerce data - sales trends, customer insights, product performance, and more!
                      </p>
                      <p className="text-sm text-slate-500 mb-6">
                        Try these example questions to get started:
                      </p>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mt-2 max-w-2xl">
                        <Button
                          variant="outline"
                          data-testid="example-question-1"
                          onClick={() => setInputMessage('What are the top selling product categories?')}
                          className="text-left justify-start h-auto py-3 px-4 hover:bg-blue-50 hover:border-blue-300"
                        >
                          <TrendingUp className="h-4 w-4 mr-2 flex-shrink-0 text-blue-600" />
                          <span className="text-sm">Top selling categories</span>
                        </Button>
                        <Button
                          variant="outline"
                          data-testid="example-question-2"
                          onClick={() => setInputMessage('Show me order status distribution')}
                          className="text-left justify-start h-auto py-3 px-4 hover:bg-emerald-50 hover:border-emerald-300"
                        >
                          <BarChart3 className="h-4 w-4 mr-2 flex-shrink-0 text-emerald-600" />
                          <span className="text-sm">Order status breakdown</span>
                        </Button>
                        <Button
                          variant="outline"
                          data-testid="example-question-3"
                          onClick={() => setInputMessage('Which cities have the most customers?')}
                          className="text-left justify-start h-auto py-3 px-4 hover:bg-purple-50 hover:border-purple-300"
                        >
                          <Users className="h-4 w-4 mr-2 flex-shrink-0 text-purple-600" />
                          <span className="text-sm">Customer locations</span>
                        </Button>
                        <Button
                          variant="outline"
                          data-testid="example-question-4"
                          onClick={() => setInputMessage('What is the average review rating?')}
                          className="text-left justify-start h-auto py-3 px-4 hover:bg-amber-50 hover:border-amber-300"
                        >
                          <Star className="h-4 w-4 mr-2 flex-shrink-0 text-amber-600" />
                          <span className="text-sm">Review analysis</span>
                        </Button>
                      </div>
                    </div>
                  ) : (
                    messages.map((message, index) => (
                      <div
                        key={index}
                        data-testid={`message-${index}`}
                        className={`flex gap-3 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                      >
                        <div
                          className={`max-w-[80%] rounded-2xl p-4 ${
                            message.role === 'user'
                              ? 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white shadow-lg'
                              : 'bg-slate-100 text-slate-900 shadow-md'
                          }`}
                        >
                          {message.role === 'assistant' && (
                            <div className="flex items-center gap-2 mb-2">
                              <Sparkles className="h-4 w-4 text-indigo-600" />
                              <Badge className="bg-indigo-100 text-indigo-700 hover:bg-indigo-100">AI Assistant</Badge>
                            </div>
                          )}
                          <p className="whitespace-pre-wrap leading-relaxed">{message.content}</p>
                          {message.data && <DataVisualization data={message.data} />}
                        </div>
                      </div>
                    ))
                  )}
                  {isLoading && (
                    <div className="flex gap-3 justify-start">
                      <div className="max-w-[80%] rounded-2xl p-4 bg-slate-100">
                        <div className="flex items-center gap-2">
                          <div className="flex gap-1">
                            <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                            <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                            <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                          </div>
                          <span className="text-sm text-slate-600">Analyzing...</span>
                        </div>
                      </div>
                    </div>
                  )}
                  <div ref={messagesEndRef} />
                </div>
              </ScrollArea>

              <Separator className="my-4" />

              {/* Input Area */}
              <div className="flex gap-3">
                <Input
                  data-testid="chat-input"
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Ask anything about your e-commerce data..."
                  className="flex-1 border-slate-300 focus:border-indigo-500 focus:ring-indigo-500 rounded-xl py-6 text-base"
                  disabled={isLoading}
                />
                <Button
                  data-testid="send-message-btn"
                  onClick={sendMessage}
                  disabled={isLoading || !inputMessage.trim()}
                  className="bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 text-white shadow-lg hover:shadow-xl transition-all duration-300 rounded-xl px-6"
                >
                  <Send className="h-5 w-5" />
                </Button>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;
