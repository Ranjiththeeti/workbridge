import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import axios from "axios";
import { Button } from "./components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "./components/ui/card";
import { Input } from "./components/ui/input";
import { Label } from "./components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./components/ui/select";
import { Badge } from "./components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./components/ui/tabs";
import { RadioGroup, RadioGroupItem } from "./components/ui/radio-group";
import { Separator } from "./components/ui/separator";
import { useToast } from "./hooks/use-toast";
import { Toaster } from "./components/ui/toaster";
import { User, Briefcase, Star, CheckCircle, Phone, Mail, MapPin, Users, ArrowRight, Award, BookOpen } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Auth Context
const AuthContext = React.createContext();

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userData = localStorage.getItem('user');
    if (token && userData) {
      setUser(JSON.parse(userData));
    }
    setLoading(false);
  }, []);

  const login = (token, userData) => {
    localStorage.setItem('token', token);
    localStorage.setItem('user', JSON.stringify(userData));
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

const useAuth = () => {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// API helper with auth headers
const apiCall = async (method, endpoint, data = null) => {
  const token = localStorage.getItem('token');
  const config = {
    method,
    url: `${API}${endpoint}`,
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  };
  
  if (data) {
    config.data = data;
  }
  
  return axios(config);
};

// Landing Page Component
const LandingPage = () => {
  const { toast } = useToast();

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-green-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-600 to-green-600 rounded-lg flex items-center justify-center">
                <Briefcase className="w-6 h-6 text-white" />
              </div>
              <h1 className="text-2xl font-bold text-gray-900">WorkBridge</h1>
            </div>
            <div className="flex space-x-4">
              <Button variant="outline" onClick={() => window.location.href = '/auth'}>
                Login
              </Button>
              <Button onClick={() => window.location.href = '/auth'}>
                Get Started
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative py-20 px-4">
        <div className="max-w-7xl mx-auto text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            Connect Skilled Workers with
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-green-600"> Local Work</span>
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            WorkBridge helps customers find verified skilled workers for painting, plumbing, cleaning, tutoring and more. 
            Workers showcase their skills through our verification system to build trust and earn more.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button size="lg" className="bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800" onClick={() => window.location.href = '/auth?type=customer'}>
              <User className="w-5 h-5 mr-2" />
              I Need Work Done
            </Button>
            <Button size="lg" variant="outline" className="border-green-600 text-green-600 hover:bg-green-50" onClick={() => window.location.href = '/auth?type=worker'}>
              <Briefcase className="w-5 h-5 mr-2" />
              I'm a Skilled Worker
            </Button>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">How WorkBridge Works</h2>
            <p className="text-lg text-gray-600">Simple, secure, and efficient way to connect work with workers</p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Users className="w-8 h-8 text-blue-600" />
              </div>
              <h3 className="text-xl font-semibold mb-3">Post Your Work</h3>
              <p className="text-gray-600">Customers post work requirements with details, budget, and timeline</p>
            </div>
            
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Award className="w-8 h-8 text-green-600" />
              </div>
              <h3 className="text-xl font-semibold mb-3">Verified Workers</h3>
              <p className="text-gray-600">Workers take skill-based quizzes to get verified and build trust</p>
            </div>
            
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <CheckCircle className="w-8 h-8 text-purple-600" />
              </div>
              <h3 className="text-xl font-semibold mb-3">Get Work Done</h3>
              <p className="text-gray-600">First verified worker to respond gets the job. Rate and review after completion</p>
            </div>
          </div>
        </div>
      </section>

      {/* Skills Section */}
      <section className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">Available Skills</h2>
            <p className="text-lg text-gray-600">Find verified workers for various services</p>
          </div>
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {[
              { name: "Painting", icon: "🎨" },
              { name: "Plumbing", icon: "🔧" },
              { name: "Cleaning", icon: "🧹" },
              { name: "Tutoring", icon: "📚" },
              { name: "Carpentry", icon: "🔨" },
              { name: "Electrical", icon: "⚡" },
              { name: "Gardening", icon: "🌱" },
              { name: "Cooking", icon: "👨‍🍳" }
            ].map((skill, index) => (
              <div key={index} className="bg-white p-6 rounded-lg text-center shadow-sm hover:shadow-md transition-shadow">
                <div className="text-3xl mb-3">{skill.icon}</div>
                <h3 className="font-semibold text-gray-900">{skill.name}</h3>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center space-x-3 mb-4 md:mb-0">
              <div className="w-8 h-8 bg-gradient-to-r from-blue-600 to-green-600 rounded-lg flex items-center justify-center">
                <Briefcase className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-bold">WorkBridge</span>
            </div>
            <p className="text-gray-400 text-center md:text-right">
              Created by Ranjith Theetla • © 2024 WorkBridge. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};

// Auth Component
const AuthPage = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [userType, setUserType] = useState('worker');
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    password: ''
  });
  const { login } = useAuth();
  const { toast } = useToast();

  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const type = urlParams.get('type');
    if (type && ['worker', 'customer'].includes(type)) {
      setUserType(type);
    }
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (isLogin) {
        const response = await apiCall('post', '/auth/login', {
          email: formData.email,
          password: formData.password
        });
        
@api_router.post("/auth/profile")
async def get_user_profile(current_user: User = Depends(get_current_user)):
    if current_user.user_type == UserType.WORKER:
        worker = await db.workers.find_one({"user_id": current_user.id})
        if worker:
            return {**Worker(**worker).dict(), "user": current_user.dict()}
        else:
            return {"user": current_user.dict(), "worker_profile": None}
    else:
        customer = await db.customers.find_one({"user_id": current_user.id})
        if customer:
            return {**Customer(**customer).dict(), "user": current_user.dict()}
        else:
            return {"user": current_user.dict(), "customer_profile": None}
        
        toast({
          title: "Success!",
          description: "Logged in successfully",
        });
      } else {
        const response = await apiCall('post', '/auth/register', {
          ...formData,
          user_type: userType
        });
        
        login(response.data.access_token, { ...formData, user_type: userType });
        
        toast({
          title: "Success!",
          description: "Account created successfully",
        });
      }
    } catch (error) {
      toast({
        title: "Error",
        description: error.response?.data?.detail || "Something went wrong",
        variant: "destructive"
      });
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-green-50 p-4">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <div className="w-12 h-12 bg-gradient-to-r from-blue-600 to-green-600 rounded-lg flex items-center justify-center mx-auto mb-4">
            <Briefcase className="w-6 h-6 text-white" />
          </div>
          <CardTitle className="text-2xl">Welcome to WorkBridge</CardTitle>
          <CardDescription>
            {isLogin ? 'Sign in to your account' : 'Create your account'}
          </CardDescription>
        </CardHeader>
        
        <CardContent>
          <Tabs value={isLogin ? 'login' : 'register'} onValueChange={(value) => setIsLogin(value === 'login')}>
            <TabsList className="grid w-full grid-cols-2">
              <TabsTrigger value="login">Login</TabsTrigger>
              <TabsTrigger value="register">Register</TabsTrigger>
            </TabsList>
            
            <form onSubmit={handleSubmit} className="space-y-4 mt-6">
              {!isLogin && (
                <>
                  <div>
                    <Label htmlFor="userType">I am a</Label>
                    <Select value={userType} onValueChange={setUserType}>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="worker">Skilled Worker</SelectItem>
                        <SelectItem value="customer">Customer</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  
                  <div>
                    <Label htmlFor="name">Full Name</Label>
                    <Input
                      id="name"
                      name="name"
                      value={formData.name}
                      onChange={handleChange}
                      required
                    />
                  </div>
                  
                  <div>
                    <Label htmlFor="phone">Phone Number</Label>
                    <Input
                      id="phone"
                      name="phone"
                      value={formData.phone}
                      onChange={handleChange}
                      required
                    />
                  </div>
                </>
              )}
              
              <div>
                <Label htmlFor="email">Email</Label>
                <Input
                  id="email"
                  name="email"
                  type="email"
                  value={formData.email}
                  onChange={handleChange}
                  required
                />
              </div>
              
              <div>
                <Label htmlFor="password">Password</Label>
                <Input
                  id="password"
                  name="password"
                  type="password"
                  value={formData.password}
                  onChange={handleChange}
                  required
                />
              </div>
              
              <Button type="submit" className="w-full">
                {isLogin ? 'Sign In' : 'Create Account'}
              </Button>
            </form>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
};

// Worker Dashboard Component
const WorkerDashboard = () => {
  const [workerProfile, setWorkerProfile] = useState(null);
  const [skills, setSkills] = useState([]);
  const [selectedSkills, setSelectedSkills] = useState([]);
  const [showProfileForm, setShowProfileForm] = useState(false);
  const { user, logout } = useAuth();
  const { toast } = useToast();

  useEffect(() => {
    fetchSkills();
    fetchWorkerProfile();
  }, []);

  const fetchSkills = async () => {
    try {
      const response = await apiCall('get', '/skills');
      setSkills(response.data.skills);
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to fetch skills",
        variant: "destructive"
      });
    }
  };

  const fetchWorkerProfile = async () => {
    try {
      const response = await apiCall('get', '/worker/profile');
      setWorkerProfile(response.data);
    } catch (error) {
      if (error.response?.status === 404) {
        setShowProfileForm(true);
      }
    }
  };

  const createWorkerProfile = async () => {
    if (selectedSkills.length === 0) {
      toast({
        title: "Error",
        description: "Please select at least one skill",
        variant: "destructive"
      });
      return;
    }

    try {
      await apiCall('post', '/worker/profile', {
        skills: selectedSkills
      });
      
      toast({
        title: "Success!",
        description: "Worker profile created successfully",
      });
      
      setShowProfileForm(false);
      fetchWorkerProfile();
    } catch (error) {
      toast({
        title: "Error",
        description: error.response?.data?.detail || "Failed to create profile",
        variant: "destructive"
      });
    }
  };

  const handleSkillToggle = (skill) => {
    setSelectedSkills(prev => 
      prev.includes(skill) 
        ? prev.filter(s => s !== skill)
        : [...prev, skill]
    );
  };

  if (showProfileForm) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50 p-4">
        <div className="max-w-2xl mx-auto">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <User className="w-6 h-6" />
                Complete Your Worker Profile
              </CardTitle>
              <CardDescription>
                Select your skills to start receiving work opportunities
              </CardDescription>
            </CardHeader>
            
            <CardContent className="space-y-6">
              <div>
                <Label className="text-base font-medium">Select Your Skills</Label>
                <p className="text-sm text-gray-600 mb-4">Choose all skills you can provide</p>
                
                <div className="grid grid-cols-2 gap-3">
                  {skills.map((skill) => (
                    <div
                      key={skill}
                      onClick={() => handleSkillToggle(skill)}
                      className={`p-4 rounded-lg border-2 cursor-pointer transition-all ${
                        selectedSkills.includes(skill)
                          ? 'border-green-500 bg-green-50'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <span className="font-medium capitalize">{skill.replace('_', ' ')}</span>
                    </div>
                  ))}
                </div>
              </div>
            </CardContent>
            
            <CardFooter className="flex gap-3">
              <Button onClick={logout} variant="outline">
                Back to Login
              </Button>
              <Button onClick={createWorkerProfile} className="flex-1">
                Create Profile
              </Button>
            </CardFooter>
          </Card>
        </div>
      </div>
    );
  }

  if (!workerProfile) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-pulse">Loading...</div>
      </div>
    );
  }

  return <WorkerProfileView profile={workerProfile} />;
};

// Worker Profile View Component
const WorkerProfileView = ({ profile }) => {
  const [activeTab, setActiveTab] = useState('profile');
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-600 to-green-600 rounded-lg flex items-center justify-center">
                <Briefcase className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">WorkBridge</h1>
                <p className="text-sm text-gray-600">Worker Dashboard</p>
              </div>
            </div>
            <Button onClick={logout} variant="outline">
              Logout
            </Button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Profile Card */}
          <div className="lg:col-span-1">
            <Card>
              <CardHeader className="text-center">
                <div className="w-20 h-20 bg-gradient-to-r from-blue-600 to-green-600 rounded-full flex items-center justify-center mx-auto mb-4">
                  <User className="w-10 h-10 text-white" />
                </div>
                <CardTitle className="flex items-center justify-center gap-2">
                  {user.name}
                  {profile.is_verified && (
                    <Badge className="bg-green-100 text-green-800">
                      <CheckCircle className="w-3 h-3 mr-1" />
                      Verified
                    </Badge>
                  )}
                </CardTitle>
                <CardDescription>Skilled Worker</CardDescription>
              </CardHeader>
              
              <CardContent className="space-y-4">
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <Mail className="w-4 h-4" />
                  {user.email}
                </div>
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <Phone className="w-4 h-4" />
                  {user.phone}
                </div>
                
                <Separator />
                
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-600">Rating</span>
                    <div className="flex items-center gap-1">
                      <Star className="w-4 h-4 text-yellow-500 fill-current" />
                      <span className="text-sm font-medium">
                        {profile.rating.toFixed(1)} ({profile.total_ratings})
                      </span>
                    </div>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-600">Completed Works</span>
                    <span className="text-sm font-medium">{profile.completed_works}</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-2">
            <Tabs value={activeTab} onValueChange={setActiveTab}>
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="profile">My Skills</TabsTrigger>
                <TabsTrigger value="quiz">Take Quiz</TabsTrigger>
              </TabsList>
              
              <TabsContent value="profile" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>My Skills</CardTitle>
                    <CardDescription>
                      Take quizzes to get verified for your skills
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      {profile.skills.map((skill) => {
                        const isVerified = profile.verified_skills.includes(skill);
                        return (
                          <div
                            key={skill}
                            className={`p-4 rounded-lg border-2 ${
                              isVerified
                                ? 'border-green-200 bg-green-50'
                                : 'border-gray-200 bg-gray-50'
                            }`}
                          >
                            <div className="flex items-center justify-between">
                              <span className="font-medium capitalize">
                                {skill.replace('_', ' ')}
                              </span>
                              {isVerified ? (
                                <Badge className="bg-green-100 text-green-800">
                                  <CheckCircle className="w-3 h-3 mr-1" />
                                  Verified
                                </Badge>
                              ) : (
                                <Badge variant="outline">
                                  Not Verified
                                </Badge>
                              )}
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>
              
              <TabsContent value="quiz">
                <QuizSection skills={profile.skills} verifiedSkills={profile.verified_skills} />
              </TabsContent>
            </Tabs>
          </div>
        </div>
      </div>
    </div>
  );
};

// Quiz Section Component
const QuizSection = ({ skills, verifiedSkills }) => {
  const [selectedSkill, setSelectedSkill] = useState('');
  const [selectedLanguage, setSelectedLanguage] = useState('english');
  const [quizQuestions, setQuizQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [showQuiz, setShowQuiz] = useState(false);
  const [quizResult, setQuizResult] = useState(null);
  const { toast } = useToast();

  const startQuiz = async () => {
    if (!selectedSkill) {
      toast({
        title: "Error",
        description: "Please select a skill first",
        variant: "destructive"
      });
      return;
    }

    try {
      const response = await apiCall('get', `/quiz/${selectedSkill}?language=${selectedLanguage}`);
      setQuizQuestions(response.data.questions);
      setAnswers({});
      setShowQuiz(true);
      setQuizResult(null);
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to load quiz questions",
        variant: "destructive"
      });
    }
  };

  const submitQuiz = async () => {
    const answersList = quizQuestions.map((_, index) => answers[index] || 0);
    
    try {
      const response = await apiCall('post', '/quiz/submit', {
        skill: selectedSkill,
        answers: answersList,
        language: selectedLanguage
      });
      
      setQuizResult(response.data);
      setShowQuiz(false);
      
      toast({
        title: response.data.passed ? "Congratulations!" : "Quiz Completed",
        description: response.data.message,
        variant: response.data.passed ? "default" : "destructive"
      });
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to submit quiz",
        variant: "destructive"
      });
    }
  };

  const unverifiedSkills = skills.filter(skill => !verifiedSkills.includes(skill));

  if (showQuiz) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BookOpen className="w-6 h-6" />
            {selectedSkill.replace('_', ' ').toUpperCase()} Quiz
          </CardTitle>
          <CardDescription>
            Answer all questions to complete the quiz (Need 3/5 to pass)
          </CardDescription>
        </CardHeader>
        
        <CardContent className="space-y-6">
          {quizQuestions.map((question, questionIndex) => (
            <div key={questionIndex} className="space-y-3">
              <h3 className="font-medium text-lg">
                {questionIndex + 1}. {question.question}
              </h3>
              
              <RadioGroup
                value={answers[questionIndex]?.toString() || ''}
                onValueChange={(value) => 
                  setAnswers(prev => ({...prev, [questionIndex]: parseInt(value)}))
                }
              >
                {question.options.map((option, optionIndex) => (
                  <div key={optionIndex} className="flex items-center space-x-2">
                    <RadioGroupItem value={optionIndex.toString()} id={`q${questionIndex}_o${optionIndex}`} />
                    <Label htmlFor={`q${questionIndex}_o${optionIndex}`} className="cursor-pointer">
                      {option}
                    </Label>
                  </div>
                ))}
              </RadioGroup>
            </div>
          ))}
        </CardContent>
        
        <CardFooter className="flex gap-3">
          <Button variant="outline" onClick={() => setShowQuiz(false)}>
            Cancel
          </Button>
          <Button onClick={submitQuiz}>
            Submit Quiz
          </Button>
        </CardFooter>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <BookOpen className="w-6 h-6" />
          Skill Verification Quiz
        </CardTitle>
        <CardDescription>
          Take quizzes to get verified and increase your credibility
        </CardDescription>
      </CardHeader>
      
      <CardContent className="space-y-6">
        {quizResult && (
          <div className={`p-4 rounded-lg ${quizResult.passed ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'}`}>
            <div className="flex items-center gap-2 mb-2">
              {quizResult.passed ? (
                <CheckCircle className="w-5 h-5 text-green-600" />
              ) : (
                <Award className="w-5 h-5 text-red-600" />
              )}
              <span className="font-medium">
                Quiz Result: {quizResult.score}/{quizResult.total}
              </span>
            </div>
            <p className="text-sm">{quizResult.message}</p>
          </div>
        )}
        
        <div className="space-y-4">
          <div>
            <Label>Select Skill for Quiz</Label>
            <Select value={selectedSkill} onValueChange={setSelectedSkill}>
              <SelectTrigger>
                <SelectValue placeholder="Choose a skill to verify" />
              </SelectTrigger>
              <SelectContent>
                {unverifiedSkills.map((skill) => (
                  <SelectItem key={skill} value={skill}>
                    {skill.replace('_', ' ').toUpperCase()}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          
          <div>
            <Label>Quiz Language</Label>
            <Select value={selectedLanguage} onValueChange={setSelectedLanguage}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="english">English</SelectItem>
                <SelectItem value="telugu">Telugu</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>
        
        {unverifiedSkills.length === 0 ? (
          <div className="text-center py-8">
            <CheckCircle className="w-12 h-12 text-green-600 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">All Skills Verified!</h3>
            <p className="text-gray-600">You have completed verification for all your skills.</p>
          </div>
        ) : (
          <Button onClick={startQuiz} className="w-full" disabled={!selectedSkill}>
            <ArrowRight className="w-4 h-4 mr-2" />
            Start Quiz
          </Button>
        )}
      </CardContent>
    </Card>
  );
};

// Main App Component
function App() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-pulse">Loading...</div>
      </div>
    );
  }

  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={user ? <Navigate to="/dashboard" /> : <LandingPage />} />
          <Route path="/auth" element={user ? <Navigate to="/dashboard" /> : <AuthPage />} />
          <Route 
            path="/dashboard" 
            element={
              user ? (
                user.user_type === 'worker' ? <WorkerDashboard /> : <div>Customer Dashboard Coming Soon</div>
              ) : (
                <Navigate to="/auth" />
              )
            } 
          />
        </Routes>
      </BrowserRouter>
      <Toaster />
    </div>
  );
}

export default function AppWrapper() {
  return (
    <AuthProvider>
      <App />
    </AuthProvider>
  );
}