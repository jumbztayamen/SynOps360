'use client';

import * as React from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useAuth } from '@/components/providers';
import { DEMO_ACCOUNTS } from '@/lib/auth';
import { cn } from '@/lib/utils';

export default function LoginPage() {
  const { login, quickLogin, isLoading, isAuthenticated } = useAuth();
  const router = useRouter();
  const [email, setEmail] = React.useState('');
  const [password, setPassword] = React.useState('');
  const [error, setError] = React.useState('');
  const [loadingAccount, setLoadingAccount] = React.useState<string | null>(null);

  // Redirect if already authenticated
  React.useEffect(() => {
    if (isAuthenticated) {
      router.push('/dashboard');
    }
  }, [isAuthenticated, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    
    try {
      await login({ username: email, password });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
    }
  };

  const handleQuickLogin = async (accountEmail: string) => {
    setError('');
    setLoadingAccount(accountEmail);
    
    try {
      await quickLogin(accountEmail);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Quick login failed');
    } finally {
      setLoadingAccount(null);
    }
  };

  return (
    <div className="flex min-h-screen">
      {/* Left: Login Form */}
      <div className="flex w-full flex-col justify-center bg-white px-8 lg:w-1/2 lg:px-12">
        <div className="mx-auto w-full max-w-sm">
          {/* Logo */}
          <div className="mb-10">
            <img
              src="/sgs-logo-horizontal-lockup-colored-4.png"
              alt="Syntegral Global Solutions Logo"
              className="h-12 w-auto" // Slightly smaller, cleaner
            />
          </div>

          <div className="mb-8">
            <h1 className="text-3xl font-bold tracking-tight text-syntegral-950">
              Welcome back
            </h1>
            <p className="mt-2 text-syntegral-600">
              Sign in to your Syn360 workspace
            </p>
          </div>

          {/* Login Card - simplified structure for clean look */}
          <div className="space-y-6">
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="email" className="text-syntegral-900">
                  Email
                </Label>
                <Input
                  id="email"
                  type="email"
                  placeholder="name@syntegral.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="bg-white border-syntegral-200 text-syntegral-900 placeholder:text-syntegral-400 focus:border-syntegral-500 focus:ring-syntegral-500"
                  disabled={isLoading}
                />
              </div>
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label htmlFor="password" className="text-syntegral-900">
                    Password
                  </Label>
                  <a href="#" className="text-sm font-medium text-syntegral-600 hover:text-syntegral-800">
                    Forgot password?
                  </a>
                </div>
                <Input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="bg-white border-syntegral-200 text-syntegral-900 placeholder:text-syntegral-400 focus:border-syntegral-500 focus:ring-syntegral-500"
                  disabled={isLoading}
                />
              </div>

              {error && (
                <div className="rounded-md bg-red-50 p-3 text-sm text-red-600 border border-red-100">
                  {error}
                </div>
              )}

              <Button
                type="submit"
                className="w-full bg-syntegral-600 text-white hover:bg-syntegral-700 shadow-sm"
                disabled={isLoading}
                isLoading={isLoading && !loadingAccount}
              >
                Sign In
              </Button>
            </form>

            <div className="relative">
              <div className="absolute inset-0 flex items-center">
                <span className="w-full border-t border-syntegral-100" />
              </div>
              <div className="relative flex justify-center text-xs uppercase">
                <span className="bg-white px-2 text-syntegral-400">
                  Or continue with
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              {DEMO_ACCOUNTS.map((account) => (
                <button
                  key={account.email}
                  onClick={() => handleQuickLogin(account.email)}
                  disabled={isLoading}
                  className={cn(
                    'flex items-center gap-3 rounded-md border border-syntegral-100 bg-white p-3 text-left transition-all hover:border-syntegral-300 hover:shadow-sm disabled:opacity-50',
                    loadingAccount === account.email && 'ring-2 ring-syntegral-500 ring-offset-1'
                  )}
                >
                  <div className={cn('h-2 w-2 flex-shrink-0 rounded-full', account.color)} />
                  <div>
                    <div className="text-sm font-medium text-syntegral-900">
                      {account.label}
                    </div>
                    <div className="text-xs text-syntegral-500">
                      {account.description}
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </div>
          
          <p className="mt-8 text-center text-xs text-syntegral-400">
            &copy; 2024 Syntegral Global Solutions. All rights reserved.
          </p>
        </div>
      </div>

      {/* Right: Brand Hero */}
      <div className="hidden w-1/2 flex-col justify-between bg-gradient-to-br from-syntegral-900 to-syntegral-800 p-12 lg:flex">
        <div className="text-syntegral-200 text-sm font-medium uppercase tracking-wider">
          SGS360 Platform
        </div>
        
        <div className="max-w-md">
          <h2 className="text-4xl font-bold text-white mb-6 leading-tight">
            Pioneering Sustainable Solutions for Global Progress
          </h2>
          <p className="text-lg text-syntegral-200 mb-8 leading-relaxed">
             Empowering local communities through systemic innovation in coconut, abaca, and agroforestry value chains.
          </p>
          
          <div className="flex gap-4">
             <div className="bg-syntegral-800/50 backdrop-blur-sm p-4 rounded-lg border border-syntegral-700">
                <div className="text-2xl font-bold text-white mb-1">20k+</div>
                <div className="text-xs text-syntegral-300 uppercase">Farmers Supported</div>
             </div>
             <div className="bg-syntegral-800/50 backdrop-blur-sm p-4 rounded-lg border border-syntegral-700">
                <div className="text-2xl font-bold text-white mb-1">₱1B+</div>
                <div className="text-xs text-syntegral-300 uppercase">Community Impact</div>
             </div>
          </div>
        </div>

        <div className="flex gap-2">
          <div className="h-1 w-8 bg-white rounded-full opacity-100"></div>
          <div className="h-1 w-8 bg-white rounded-full opacity-30"></div>
          <div className="h-1 w-8 bg-white rounded-full opacity-30"></div>
        </div>
      </div>
    </div>
  );
}
