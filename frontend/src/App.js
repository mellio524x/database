import { useEffect, useState } from "react";
import "./App.css";
import axios from "axios";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Badge } from "./components/ui/badge";
import { Separator } from "./components/ui/separator";
import { Search, Mail, Building2, DollarSign, Calendar, MessageSquare, User } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [contacts, setContacts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState("");
  const [error, setError] = useState(null);

  const fetchContacts = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API}/contacts`);
      setContacts(response.data);
      setError(null);
    } catch (e) {
      console.error("Error fetching contacts:", e);
      setError("Failed to fetch contacts. Please check your connection.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchContacts();
  }, []);

  const filteredContacts = contacts.filter(contact =>
    contact.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    contact.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
    contact.company.toLowerCase().includes(searchTerm.toLowerCase()) ||
    contact.project.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const formatDate = (dateString) => {
    try {
      return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch {
      return 'Invalid Date';
    }
  };

  const getStatusColor = (status) => {
    switch (status.toLowerCase()) {
      case 'new':
        return 'bg-blue-500/10 text-blue-400 border-blue-500/20';
      case 'in-progress':
        return 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20';
      case 'completed':
        return 'bg-green-500/10 text-green-400 border-green-500/20';
      default:
        return 'bg-gray-500/10 text-gray-400 border-gray-500/20';
    }
  };

  const getBudgetColor = (budget) => {
    if (budget.includes('Under $100')) return 'text-blue-400';
    if (budget.includes('$100-$500')) return 'text-green-400';
    if (budget.includes('$500+')) return 'text-purple-400';
    return 'text-gray-400';
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-gray-900 to-black flex items-center justify-center">
        <div className="flex flex-col items-center space-y-4">
          <div className="w-12 h-12 border-4 border-blue-500/30 border-t-blue-500 rounded-full animate-spin"></div>
          <p className="text-gray-300 text-lg">Loading contacts...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-gray-900 to-black flex items-center justify-center">
        <div className="text-center space-y-4">
          <div className="text-red-400 text-xl">⚠️ Error</div>
          <p className="text-gray-300 text-lg">{error}</p>
          <button 
            onClick={fetchContacts}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-gray-900 to-black">
      {/* Header */}
      <div className="bg-black/20 backdrop-blur-lg border-b border-gray-800/50 sticky top-0 z-10">
        <div className="container mx-auto px-6 py-6">
          <div className="flex flex-col space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-3xl font-bold text-white mb-2">Contact Viewer</h1>
                <p className="text-gray-400">Manage and view your contact inquiries</p>
              </div>
              <div className="text-right">
                <div className="text-2xl font-bold text-blue-400">{filteredContacts.length}</div>
                <div className="text-sm text-gray-400">Total Contacts</div>
              </div>
            </div>
            
            {/* Search Bar */}
            <div className="relative">
              <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Search contacts by name, email, company, or project..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-12 pr-4 py-3 bg-gray-800/50 border border-gray-700/50 rounded-xl text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 transition-all"
              />
            </div>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="container mx-auto px-6 py-8">
        {filteredContacts.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-gray-500 text-6xl mb-4">📪</div>
            <h3 className="text-xl text-gray-300 mb-2">No contacts found</h3>
            <p className="text-gray-500">
              {searchTerm ? "Try adjusting your search terms" : "No contacts available to display"}
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredContacts.map((contact) => (
              <Card key={contact.id} className="bg-gray-800/30 border-gray-700/50 hover:bg-gray-800/50 transition-all duration-300 hover:scale-[1.02] hover:shadow-xl hover:shadow-blue-500/10">
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <CardTitle className="text-white text-lg flex items-center gap-2 mb-1">
                        <User className="w-4 h-4 text-blue-400" />
                        {contact.name}
                      </CardTitle>
                      <CardDescription className="text-gray-400 flex items-center gap-2">
                        <Mail className="w-4 h-4" />
                        {contact.email}
                      </CardDescription>
                    </div>
                    <Badge className={`${getStatusColor(contact.status)} font-medium`}>
                      {contact.status}
                    </Badge>
                  </div>
                </CardHeader>
                
                <CardContent className="space-y-4">
                  {/* Company and Project */}
                  <div className="space-y-2">
                    {contact.company && (
                      <div className="flex items-center gap-2 text-sm">
                        <Building2 className="w-4 h-4 text-gray-400" />
                        <span className="text-gray-300">{contact.company}</span>
                      </div>
                    )}
                    <div className="flex items-center gap-2 text-sm">
                      <div className="w-4 h-4 bg-blue-500/20 rounded flex items-center justify-center">
                        <div className="w-2 h-2 bg-blue-400 rounded"></div>
                      </div>
                      <span className="text-gray-300">{contact.project}</span>
                    </div>
                  </div>

                  <Separator className="bg-gray-700/50" />

                  {/* Message */}
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 text-sm text-gray-400">
                      <MessageSquare className="w-4 h-4" />
                      <span>Message</span>
                    </div>
                    <p className="text-gray-300 text-sm bg-gray-800/30 p-3 rounded-lg leading-relaxed">
                      {contact.message.length > 100 
                        ? `${contact.message.substring(0, 100)}...` 
                        : contact.message
                      }
                    </p>
                  </div>

                  <Separator className="bg-gray-700/50" />

                  {/* Budget and Date */}
                  <div className="flex items-center justify-between text-sm">
                    <div className="flex items-center gap-2">
                      <DollarSign className="w-4 h-4 text-gray-400" />
                      <span className={`font-medium ${getBudgetColor(contact.budget)}`}>
                        {contact.budget || 'Not specified'}
                      </span>
                    </div>
                    <div className="flex items-center gap-2 text-gray-400">
                      <Calendar className="w-4 h-4" />
                      <span>{formatDate(contact.created_at)}</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;