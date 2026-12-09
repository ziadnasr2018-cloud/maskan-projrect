export type Role = 'tenant' | 'host' | 'admin';
export type TenantSubtype = 'student' | 'worker' | 'foreign_guest';
export type UserStatus = 'active' | 'inactive';
export type Language = 'en' | 'ar';
export type ThemeMode = 'light' | 'dark';

export type PropertyType =
  | 'Private Apartment'
  | 'Shared Accommodation'
  | 'Private Room'
  | 'Studio'
  | 'Individual Bed'
  | 'Host Family';

export type FurnishingType = 'furnished' | 'unfurnished';
export type VerificationStatus = 'pending' | 'verified' | 'rejected';
export type PublicationStatus = 'draft' | 'published' | 'unpublished';
export type AvailabilityStatus = 'available' | 'occupied' | 'unavailable';
export type RentalRequestStatus = 'pending' | 'accepted' | 'rejected' | 'cancelled';

export type ViewKey =
  | 'login'
  | 'register'
  | 'tenant_onboarding'
  | 'tenant_home'
  | 'find_home'
  | 'property_details'
  | 'compare'
  | 'favorites'
  | 'tenant_requests'
  | 'profile'
  | 'host_dashboard'
  | 'host_add_property'
  | 'host_manage_properties'
  | 'host_requests'
  | 'admin_dashboard'
  | 'admin_users'
  | 'admin_properties';

export interface User {
  id: number;
  fullName: string;
  email: string;
  phone: string;
  password: string;
  role: Role;
  subtype: TenantSubtype | null;
  status: UserStatus;
  university: string;
  major: string;
  workplace: string;
  nationality: string;
  preferredLanguage: Language;
  bio: string;
  createdAt: string;
}

export interface TenantPreferences {
  userId: number;
  preferredCity: string;
  preferredNeighborhood: string;
  minBudget: number;
  maxBudget: number;
  propertyTypes: PropertyType[];
  furnishing: 'furnished' | 'unfurnished' | 'any';
  bedrooms: number;
  bathrooms: number;
  stayDuration: string;
  distancePreference: string;
  facilities: string[];
  university: string;
  universityDistance: string;
  workplace: string;
  workplaceDistance: string;
  nationality: string;
  preferredLanguage: Language;
  onboardingCompleted: boolean;
}

export interface PropertyImage {
  id: number;
  propertyId: number;
  imagePath: string;
  isPrimary: boolean;
  caption: string;
}

export interface SharedDetails {
  availableBeds: number;
  roomType: string;
  sharedFacilities: string[];
}

export interface HostFamilyDetails {
  privateRoomDetails: string;
  mealsIncluded: boolean;
  wifiIncluded: boolean;
  familyRules: string;
}

export interface Property {
  id: number;
  hostId: number;
  title: string;
  titleAr: string;
  description: string;
  descriptionAr: string;
  propertyType: PropertyType;
  city: string;
  neighborhood: string;
  address: string;
  monthlyRent: number;
  deposit: number;
  utilities: string;
  contractType: string;
  bedrooms: number;
  bathrooms: number;
  beds: number;
  furnishing: FurnishingType;
  availableDate: string;
  stayDurationMin: string;
  distanceNote: string;
  facilities: string[];
  houseRules: string[];
  sharedDetails: SharedDetails | null;
  hostFamilyDetails: HostFamilyDetails | null;
  architecturalCode: string;
  verificationStatus: VerificationStatus;
  rejectionReason: string;
  publicationStatus: PublicationStatus;
  availabilityStatus: AvailabilityStatus;
  createdAt: string;
  images: PropertyImage[];
}

export interface RentalRequest {
  id: number;
  propertyId: number;
  tenantId: number;
  hostId: number;
  moveInDate: string;
  stayDuration: string;
  message: string;
  status: RentalRequestStatus;
  createdAt: string;
}

export interface NotificationItem {
  id: number;
  userId: number;
  title: string;
  titleAr: string;
  body: string;
  bodyAr: string;
  isRead: boolean;
  createdAt: string;
}

export interface HostMessage {
  id: number;
  propertyId: number;
  senderId: number;
  recipientId: number;
  message: string;
  createdAt: string;
}

export interface MatchBreakdown {
  total: number;
  budgetScore: number;
  locationScore: number;
  typeScore: number;
  furnishingScore: number;
  facilitiesScore: number;
  reasons: string[];
}

export interface FilterState {
  search: string;
  city: string;
  neighborhood: string;
  minRent: string;
  maxRent: string;
  propertyType: string;
  bedrooms: string;
  bathrooms: string;
  furnishing: string;
  verifiedOnly: boolean;
  availableOnly: boolean;
  facilities: string[];
  distancePreference: string;
  stayDuration: string;
  sortBy: 'best_match' | 'lowest_price' | 'highest_price' | 'recently_added';
}

export interface SmartSearchResult {
  reply: string;
  matchedIds: number[];
  reasons: Record<string, string>;
}

export interface MaskanDatabaseState {
  users: User[];
  preferences: Record<number, TenantPreferences>;
  properties: Property[];
  favorites: Array<{ userId: number; propertyId: number; createdAt: string }>;
  rentalRequests: RentalRequest[];
  notifications: NotificationItem[];
  hostMessages: HostMessage[];
  nextIds: {
    user: number;
    property: number;
    image: number;
    request: number;
    notification: number;
    message: number;
  };
}
